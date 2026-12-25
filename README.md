# Estate Enquiry Follow-Up Kit

A small open-source tool for estate agencies. It turns a CSV export of property enquiries into a reviewed follow-up plan.

It sends nothing. Your team checks every draft before use.

## What it does

- Removes duplicate enquiries
- Checks email format
- Scores urgency with simple, visible rules
- Groups enquiries as hot, warm or cold
- Suggests the next follow-up time
- Drafts a short first reply

## Run it

Python 3.10 or newer. No packages to install.

```bash
python3 followup.py examples/enquiries.csv -o followup-plan.csv
```

Input columns:

```csv
name,email,phone,property_ref,message,received_at
```

`received_at` uses ISO format, for example `2026-12-25T09:00:00+00:00`.

## Test it

```bash
python3 -m unittest discover -s tests -v
```

## Why

Portal enquiries go cold when nobody owns the next step. This kit gives a small agency a clear queue without buying a full CRM first.

Built by Imtiaz Ahmed, Deskwave AI. MIT licensed. Use it, change it, share it.
