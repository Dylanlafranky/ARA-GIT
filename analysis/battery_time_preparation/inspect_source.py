from pathlib import Path
import zipfile, json, csv, io
import openpyxl

ROOT = Path(__file__).resolve().parent
SRC = ROOT / 'sources'
with zipfile.ZipFile(SRC / 'cfg.zip') as z:
    names = z.namelist()
    print('CONFIG FILES', names[:8])
    cells = []
    for name in names:
        if '/cell_cfg_' in name or name.startswith('cell_cfg_'):
            rows = list(csv.DictReader(io.StringIO(z.read(name).decode('utf-8-sig')), delimiter=';'))
            for row in rows:
                row['source_member'] = name
            cells.extend(rows)
    (SRC / 'cell_config.json').write_text(json.dumps(cells, indent=2), encoding='utf-8')
    print('CONFIG COUNT', len(cells))
    print(json.dumps(cells[:2], indent=2))
wb = openpyxl.load_workbook(SRC / 'Data_Structure_v05.3.xlsx', read_only=True, data_only=True)
print('SCHEMA SHEETS', wb.sheetnames)
out = {}
for sheet in wb:
    if 'PLS' in sheet.title.upper() or 'PULSE' in sheet.title.upper() or sheet.title == 'CFG':
        rows = [list(r) for r in sheet.iter_rows(values_only=True)]
        out[sheet.title] = rows
(SRC / 'schema_selected.json').write_text(json.dumps(out, indent=2, default=str), encoding='utf-8')
for name, rows in out.items():
    print('SHEET', name)
    for row in rows[:45]:
        print(str(row)[:300])
with zipfile.ZipFile(SRC / 'cell_plsv2.zip') as z:
    print('PULSE MEMBERS', len(z.namelist()), z.namelist()[:5])
