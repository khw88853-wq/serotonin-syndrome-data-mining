"""Offline validation/plotting of the user-supplied STRING TSV. No API calls.

Example from the project root:
python -B experiment/string_network_20261116_01/analyze.py --output-dir experiment/string_network_reproduce_new
Existing result files are never overwritten. Expected scores are validation
assertions only: all exported rows and plotted edges come from the input TSV.
"""
import argparse
import collections
import csv
import datetime
from decimal import Decimal, InvalidOperation
import hashlib
import io
import json
import os
from pathlib import Path
import platform
import re
import tempfile

ROOT = Path(__file__).resolve().parents[2]
INPUT = ROOT / 'data/string_9606_score700_20261116_01/network_raw.tsv'
SEEDS = {'MAOA', 'ALDH2', 'SLC6A4', 'CYP2D6'}
CHANNELS = {
    'nscore': 'neighborhood', 'fscore': 'gene fusion',
    'pscore': 'phylogenetic co-occurrence', 'ascore': 'co-expression',
    'escore': 'experimental', 'dscore': 'database', 'tscore': 'text mining',
}
EXPECTED = {
    frozenset(('SLC6A4', 'MAOA')): Decimal('0.938'),
    frozenset(('ALDH2', 'MAOA')): Decimal('0.969'),
    frozenset(('MAOA', 'CYP2D6')): Decimal('0.961'),
}
OUTPUTS = ['interactions.csv', 'proteins.csv', 'string_network.png',
           'source_manifest.json', 'verification.json', 'original_files_sha256.json']

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def dump(path, obj):
    with path.open('x', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)

def csv_output(path, fields, rows):
    with path.open('x', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

def validate(path):
    raw = path.read_bytes()
    if not raw:
        raise ValueError('Empty TSV; no results will be generated.')
    text = raw.decode('utf-8-sig')
    reader = csv.DictReader(io.StringIO(text, newline=''), delimiter='\t')
    fields = reader.fieldnames or []
    required = ['stringId_A', 'stringId_B', 'preferredName_A', 'preferredName_B',
                'ncbiTaxonId', 'score', *CHANNELS]
    if len(fields) != len(set(fields)) or not set(required).issubset(fields):
        raise ValueError('Missing or duplicated STRING columns.')
    rows = list(reader)
    if len(rows) != 3:
        raise ValueError(f'Expected 3 returned rows, found {len(rows)}. No invented edges.')
    missing = {col: sum(row.get(col) is None or row.get(col) == '' for row in rows) for col in fields}
    if any(missing.values()) or any(None in row for row in rows):
        raise ValueError('Ragged TSV or missing value.')
    duplicate_rows = len(rows) - len({tuple(row[col] for col in fields) for row in rows})
    if duplicate_rows:
        raise ValueError('Duplicate raw rows.')
    gene_to_id = {}
    pairs = {}
    degree = collections.Counter()
    for row in rows:
        if row['ncbiTaxonId'] != '9606':
            raise ValueError('Non-human taxonomy encountered.')
        for suffix in ('A', 'B'):
            gene, identifier = row['preferredName_' + suffix], row['stringId_' + suffix]
            if gene not in SEEDS or re.fullmatch(r'9606\.ENSP\d+', identifier) is None:
                raise ValueError('Unexpected seed or non-human/invalid STRING ID.')
            if gene in gene_to_id and gene_to_id[gene] != identifier:
                raise ValueError('Inconsistent gene-to-STRING mapping.')
            gene_to_id[gene] = identifier
        a, b = row['preferredName_A'], row['preferredName_B']
        if a == b:
            raise ValueError('Unexpected self edge.')
        pair = frozenset((a, b))
        if pair in pairs:
            raise ValueError('Duplicate undirected pair, including reversed duplicate.')
        for col in ('score', *CHANNELS):
            try:
                value = Decimal(row[col])
            except InvalidOperation as exc:
                raise ValueError('Invalid numeric channel score: ' + col) from exc
            if not value.is_finite() or not Decimal('0') <= value <= Decimal('1'):
                raise ValueError('Channel score outside [0, 1]: ' + col)
        score = Decimal(row['score'])
        if score < Decimal('0.700'):
            raise ValueError('Returned score is below the requested 700/1000 threshold.')
        pairs[pair] = score
        degree.update((a, b))
    if gene_to_id.keys() != SEEDS or len(set(gene_to_id.values())) != 4:
        raise ValueError('Expected exactly four unique human proteins.')
    if pairs != EXPECTED:
        raise ValueError('Observed pairs/scores do not match the reported result. No substitutions made.')
    return raw, fields, rows, missing, duplicate_rows, gene_to_id, degree

def draw(rows, output):
    # A new private cache avoids writing into any existing project/user cache.
    with tempfile.TemporaryDirectory(prefix='string_plot_cache_') as cache:
        os.environ['MPLCONFIGDIR'] = cache
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        positions = {'MAOA': (0, 0), 'ALDH2': (-1.65, 1.15),
                     'SLC6A4': (1.65, 1.15), 'CYP2D6': (0, -1.55)}
        with plt.rc_context({'font.family': 'DejaVu Sans', 'font.size': 12}):
            fig, ax = plt.subplots(figsize=(10, 8), dpi=300)
            for row in rows:
                a, b = row['preferredName_A'], row['preferredName_B']
                x1, y1 = positions[a]; x2, y2 = positions[b]
                ax.plot([x1, x2], [y1, y2], color='#526777', linewidth=2.5, zorder=1)
                mx, my = (x1+x2)/2, (y1+y2)/2
                ax.text(mx, my, row['score'], ha='center', va='center', fontsize=13,
                        color='#162B3A', zorder=4,
                        bbox={'facecolor': 'white', 'edgecolor': '#D3DDE4',
                              'boxstyle': 'round,pad=0.3'})
            for gene, (x, y) in positions.items():
                ax.scatter([x], [y], s=5600, color='#205D7B', edgecolor='#143B50',
                           linewidth=1.2, zorder=3)
                ax.text(x, y, gene, color='white', weight='bold', fontsize=14,
                        ha='center', va='center', zorder=5)
            ax.set_xlim(-2.4, 2.4); ax.set_ylim(-2.2, 1.9)
            ax.set_aspect('equal'); ax.axis('off')
            fig.suptitle('STRING functional association network', fontsize=20, weight='bold', y=0.96)
            fig.text(0.5, 0.905,
                     'Homo sapiens (9606) | 4 selected proteins | 3 returned associations | score >= 0.700',
                     ha='center', fontsize=10.5)
            fig.text(0.5, 0.035,
                     'Only TSV-observed edges are drawn. Associations are not proof of direct binding or combination toxicity.\n'
                     'Layout is illustrative; distances and node positions have no molecular meaning. Labels are combined scores.',
                     ha='center', fontsize=8.5, linespacing=1.5)
            fig.subplots_adjust(left=0.04, right=0.96, bottom=0.13, top=0.86)
            fig.savefig(output, dpi=300, metadata={'Software': 'Matplotlib'})
            plt.close(fig)
        return matplotlib.__version__

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, default=INPUT)
    parser.add_argument('--output-dir', type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    path, out = args.input.resolve(), args.output_dir.resolve()
    experiment_root = (ROOT/'experiment').resolve()
    if experiment_root not in out.parents:
        raise ValueError('Output must be a subfolder of this project experiment directory.')
    # Validate all biological records before creating result files.
    raw, fields, rows, missing, duplicates, mapping, degree = validate(path)
    if any((out/name).exists() for name in OUTPUTS):
        raise FileExistsError('Result exists; choose a fresh --output-dir. Nothing overwritten.')
    protected = {}
    for folder in ('data', 'experiment', 'skill', 'report'):
        for p in (ROOT/folder).rglob('*'):
            if p.is_file() and out not in p.parents:
                protected[str(p.relative_to(ROOT))] = sha(p)
    out.mkdir(parents=True, exist_ok=True)
    dump(out/'original_files_sha256.json', protected)
    exported = []
    for line_number, row in enumerate(rows, 2):
        exported.append({**row, 'score_1000_scale': str(Decimal(row['score'])*1000),
                         'original_tsv_line': line_number})
    csv_output(out/'interactions.csv', fields+['score_1000_scale', 'original_tsv_line'], exported)
    csv_output(out/'proteins.csv', ['gene_symbol', 'string_id', 'ncbi_taxon_id', 'observed_degree'],
               [{'gene_symbol': gene, 'string_id': mapping[gene], 'ncbi_taxon_id': 9606,
                 'observed_degree': degree[gene]} for gene in sorted(mapping)])
    mpl_version = draw(rows, out/'string_network.png')
    digest = hashlib.sha256(raw).hexdigest()
    manifest = {
        'source_database': 'STRING', 'local_input_path': str(path),
        'input_relative_path': str(path.relative_to(ROOT)) if path.is_relative_to(ROOT) else None,
        'input_bytes': len(raw), 'input_sha256': digest,
        'local_validation_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'retrieval_method': 'User reported successful official API download using Windows CMD; no request made by this script',
        'provided_download_command_url': 'https://string-db.org/api/tsv/network?identifiers=MAOA%0DALDH2%0DSLC6A4%0DCYP2D6&species=9606&required_score=700&add_nodes=0&network_type=functional',
        'reported_query': {'species': 9606, 'required_score': 700, 'add_nodes': 0,
                           'network_type': 'functional', 'identifiers': sorted(SEEDS)},
        'database_release_version': None, 'exact_original_retrieval_timestamp': None,
        'provenance_limit': 'URL and query are download-command/user records, not embedded metadata in the TSV. No archived HTTP headers or version response supplied.',
        'verified_from_tsv': ['three unique undirected pairs', 'four named human STRING IDs',
                              'all combined/channel scores numeric and in [0,1]',
                              'all combined scores >= 0.700', 'exact reported pairs and scores'],
        'channel_definitions': CHANNELS,
        'source_url_for_channel_documentation': 'https://string-db.org/help/api/',
        'interpretation': 'STRING functional association scores are not measured binding affinities, disease probabilities, or clinical toxicity risks.',
    }
    dump(out/'source_manifest.json', manifest)
    changed = [n for n, h in protected.items() if not (ROOT/n).is_file() or sha(ROOT/n) != h]
    if sha(path) != digest or changed:
        raise RuntimeError('Protected input changed during processing: ' + str(changed))
    verification = {
        'passed': True, 'input_encoding': 'UTF-8 compatible (ASCII-only bytes)',
        'delimiter': 'tab', 'header_column_count': len(fields), 'data_rows': len(rows),
        'unique_proteins': len(mapping), 'unique_undirected_connections': len(rows),
        'all_taxonomy_ids_9606': True, 'missing_values_by_column': missing,
        'duplicate_full_rows': duplicates, 'duplicate_undirected_pairs': 0,
        'all_scores_at_least_0_700': True, 'reported_three_pairs_and_scores_match': True,
        'input_sha256': digest, 'input_hash_unchanged': True,
        'protected_file_count': len(protected), 'all_protected_files_unchanged': not changed,
        'changed_protected_files': changed, 'python': platform.python_version(),
        'matplotlib': mpl_version, 'network_access_or_api_calls': 0,
        'graph_edges_generated_from_input_rows_only': True,
        'layout': 'fixed illustrative positions; undirected, uniform edge width, equal node size',
        'output_hashes': {name: sha(out/name) for name in OUTPUTS if name!='verification.json'},
    }
    dump(out/'verification.json', verification)
    print(json.dumps({'output_directory': str(out), 'passed': True, 'rows': len(rows),
                      'unique_proteins': len(mapping), 'source_sha256': digest,
                      'protected_files_unchanged': len(protected), 'matplotlib': mpl_version},
                     ensure_ascii=True), flush=True)

if __name__ == '__main__':
    main()
