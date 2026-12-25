"""Run the JPL CSV analysis and export aggregate results. Does not download data."""

import argparse
import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import duckdb


def main():
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--csv', required=True, type=Path)
    parser.add_argument('--database', type=Path, default=root / 'data/processed/ev_charging.duckdb')
    parser.add_argument('--output-dir', type=Path, default=root / 'reports/tables')
    args = parser.parse_args()
    source = args.csv.resolve()
    if not source.is_file():
        parser.error(f'CSV not found: {source}')
    args.database.parent.mkdir(parents=True, exist_ok=True)
    args.output_dir.mkdir(parents=True, exist_ok=True)

    required = {'sessionID', 'userID', 'siteID', 'clusterID', 'connectionTime',
                'disconnectTime', 'kWhDelivered'}
    with source.open(newline='', encoding='utf-8-sig') as handle:
        missing = required - set(next(csv.reader(handle), []))
    if missing:
        parser.error('Missing columns: ' + ', '.join(sorted(missing)))

    with duckdb.connect(str(args.database)) as con:
        con.execute('BEGIN TRANSACTION')
        try:
            con.execute('CREATE OR REPLACE TABLE jpl_sessions AS '
                        'SELECT * FROM read_csv(?, header=true, all_varchar=true)', [str(source)])
            for filename in ('01_clean_data.sql', '02_retention.sql',
                             '03_funnel.sql', '04_reconciliation_checks.sql'):
                con.execute((root / 'sql' / filename).read_text())
            results = con.execute('SELECT * FROM validation_results ORDER BY check_name').fetchall()
            failures = [name for name, status in results if status != 'PASS']
            for name, status in results:
                print(f'{status}: {name}')
            if failures:
                raise ValueError('Reconciliation failed: ' + ', '.join(failures))
            con.execute('COMMIT')
        except Exception:
            con.execute('ROLLBACK')
            raise

        exports = {
            'identification_by_quarter': 'SELECT * FROM identification_by_quarter ORDER BY quarter',
            'cohort_with_users': 'SELECT * FROM cohort_with_users ORDER BY first_corhot, week_since_first',
            'retention_summary': 'SELECT * FROM retention_summary ORDER BY first_corhot, week_since_first',
            'funnel_summary': 'SELECT * FROM funnel_summary',
            'customer_sessions_count': 'SELECT * FROM customer_sessions_count',
            'session_rate_summary': 'SELECT * FROM session_rate_summary',
            'cohort_outliers': 'SELECT * FROM cohort_outliers ORDER BY first_corhot',
            'validation_results': 'SELECT * FROM validation_results ORDER BY check_name',
        }
        for name, query in exports.items():
            result = con.execute(query)
            with (args.output_dir / f'{name}.csv').open('w', newline='', encoding='utf-8') as handle:
                writer = csv.writer(handle)
                writer.writerow([column[0] for column in result.description])
                writer.writerows(result.fetchall())

        count, start, end = con.execute('SELECT count(*), min(connectionTime_ts), '
                                        'max(connectionTime_ts) FROM sessions_clean').fetchone()
        digest = hashlib.sha256()
        with source.open('rb') as handle:
            for chunk in iter(lambda: handle.read(1024 * 1024), b''):
                digest.update(chunk)
        manifest = {
            'source_filename': source.name,
            'source_sha256': digest.hexdigest(),
            'rows': count,
            'observed_start': str(start),
            'observed_end': str(end),
            'generated_at_utc': datetime.now(timezone.utc).isoformat(),
            'duckdb_version': duckdb.__version__,
            'coverage_status': 'Unverified; passing SQL checks does not establish download completeness.',
        }
        (args.output_dir / 'run_manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    print(f'Exported aggregate tables to {args.output_dir.resolve()}')
    print('Download completeness is unverified; interpret results as preliminary.')


if __name__ == '__main__':
    main()
