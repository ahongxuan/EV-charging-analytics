"""Download JPL sessions, preserving existing CSV records and deduplicating IDs.

Set ACN_API_TOKEN in the environment. Legacy CSVs contain no trustworthy page
cursor, so each run follows pagination from page 1 and merges by sessionID.
"""

import argparse
import csv
import json
import os
from pathlib import Path
from urllib.parse import urljoin, urlparse

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

API_BASE = 'https://ev.caltech.edu/api/v1/'
FIRST_PAGE = API_BASE + 'sessions/jpl?page=1'


def session_key(row):
    value = row.get('sessionID')
    if value is None or not str(value).strip():
        raise ValueError('A record has no sessionID; stopping to avoid losing data.')
    return str(value)


def read_existing(path):
    records = {}
    if path.exists():
        with path.open(newline='', encoding='utf-8-sig') as handle:
            # CSV fields stay strings, preserving zero-padded identifiers.
            for row in csv.DictReader(handle):
                records[session_key(row)] = row
    return records


def write_csv_atomic(path, records):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + '.tmp')
    fields = sorted({key for row in records.values() for key in row})
    with temporary.open('w', newline='', encoding='utf-8') as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for row in records.values():
            writer.writerow({key: json.dumps(value, ensure_ascii=False)
                             if isinstance(value, (dict, list)) else value
                             for key, value in row.items()})
    temporary.replace(path)


def next_url(href):
    candidate = urljoin(API_BASE, href)
    parsed = urlparse(candidate)
    if (parsed.scheme != 'https' or parsed.netloc != 'ev.caltech.edu'
            or parsed.path.rstrip('/') != '/api/v1/sessions/jpl'):
        raise ValueError('Unexpected pagination destination; stopping.')
    return candidate


def download(token, partial, output, checkpoint_every=50):
    if checkpoint_every < 1:
        raise ValueError('checkpoint_every must be at least 1')
    if partial.resolve() == output.resolve():
        raise ValueError('Partial and completed output paths must be different.')
    records = read_existing(partial)
    print(f'Loaded {len(records)} unique saved sessions; checking API pages from page 1.')
    seen_ids = set()
    visited = set()
    url = FIRST_PAGE
    pages = 0
    expected_total = None
    with requests.Session() as session:
        retries = Retry(total=5, backoff_factor=2,
                        status_forcelist=[429, 500, 502, 503, 504],
                        allowed_methods=['GET'], respect_retry_after_header=True)
        session.mount('https://', HTTPAdapter(max_retries=retries))
        session.auth = (token, '')
        try:
            while url:
                if url in visited:
                    raise ValueError('Pagination repeated a URL; stopping.')
                visited.add(url)
                response = session.get(url, timeout=(10, 30), allow_redirects=False)
                if response.is_redirect:
                    raise ValueError('Unexpected API redirect; stopping.')
                response.raise_for_status()
                data = response.json()
                if not isinstance(data, dict) or not isinstance(data.get('_items'), list):
                    raise ValueError('API response does not contain a session list.')
                items = data['_items']
                # Validate the whole page before merging it.
                keys = [session_key(row) for row in items]
                seen_ids.update(keys)
                records.update(zip(keys, items))
                total = data.get('_meta', {}).get('total')
                if total is not None:
                    total = int(total)
                    if expected_total is not None and total != expected_total:
                        raise ValueError('API total changed during this run; rerun to reconcile.')
                    expected_total = total
                pages += 1
                href = data.get('_links', {}).get('next', {}).get('href')
                if href is not None and not isinstance(href, str):
                    raise ValueError('Invalid next-page link.')
                url = next_url(href) if href else None
                print(f'Page {pages}: {len(records)} unique sessions saved in memory')
                if pages % checkpoint_every == 0:
                    write_csv_atomic(partial, records)
                    print('Checkpoint saved')
            if expected_total is not None and len(seen_ids) != expected_total:
                raise ValueError('Unique fetched sessions do not match the API total.')
            if set(records) != seen_ids:
                raise ValueError('Saved sessions include IDs absent from this API traversal; investigate.')
        except (Exception, KeyboardInterrupt):
            if records:
                write_csv_atomic(partial, records)
            print('Download interrupted. Partial progress retained; completed output not replaced.')
            raise
    write_csv_atomic(partial, records)
    write_csv_atomic(output, records)
    print(f'Done: {len(records)} unique sessions written to {output}')


def main():
    root = Path(__file__).resolve().parents[2]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--partial', type=Path, default=root / 'data/raw/jpl_sessions_partial.csv')
    parser.add_argument('--output', type=Path, default=root / 'data/raw/jpl_sessions.csv')
    parser.add_argument('--checkpoint-every', type=int, default=50)
    args = parser.parse_args()
    token = os.environ.get('ACN_API_TOKEN', '').strip()
    if not token:
        parser.error('Set ACN_API_TOKEN in your environment before downloading.')
    download(token, args.partial, args.output, args.checkpoint_every)


if __name__ == '__main__':
    main()
