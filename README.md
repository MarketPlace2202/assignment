1. Read PDF page by page.

2. Determine whether the page is digital or scanned.

3. For digital pages use pdfplumber/Camelot to detect tables.

4. For scanned pages use OCR.

5. Extract rows, columns, and cell values.

6. Merge multi-page tables using header similarity.

7. Export tables into JSON and CSV/Excel formats.

8. Ignore all narrative text, headers, footers, and page numbers.



                main.py
                   │
                   ▼
          PDFProcessor
                   │
      ┌────────────┴────────────┐
      ▼                         ▼
Digital PDF              Scanned PDF
      │                         │
      ▼                         ▼
TableExtractor          OCRProcessor
      │                         │
      └────────────┬────────────┘
                   ▼
             TableMerger
                   ▼
             DataCleaner
                   ▼
               Exporter
                   ▼
         JSON / CSV / Excel


#module blurprint 
niraj@HW-LP-48 assignment  % tree


.
├── README.md
├── Task
│   ├── docs
│   │   ├── Interview_Task.pdf
│   │   ├── doc_01.pdf
│   │   ├── doc_02.pdf
│   │   └── doc_03.pdf
│   ├── extractor
│   │   ├── data_cleaner.py
│   │   ├── exporter.py
│   │   ├── ocr_processor.py
│   │   ├── pdf_processor.py
│   │   ├── table_extractor.py
│   │   └── table_merger.py 
│   ├── input
│   ├── output
│   ├── requirements.txt
│   └── utility
│       ├── helpers.py
│       └── logger.py
└── main.py

7 directories, 15 files


pdf_processor.py

        Responsibility:

        Open PDF

        Read Pages

        Determine PDF Type

table_extractor.py

    Responsibility:

        Detect tables

        Extract rows

        Extract columns

ocr_processor.py

    Responsibility:

        For scanned PDFs.

Logic
        No text?

        ↓

        Convert page to image

        ↓

        OCR

        ↓

        Extract table


Project Walkthrough - PDF Table Extraction Challenge
We have successfully implemented a complete, modular PDF Table Extraction pipeline from scratch. The pipeline supports both digital (bordered and borderless) and scanned PDF documents, and includes features like table continuation detection across pages, header normalization, and multi-format exports.

Changes Made
Helper Functions (Task/utility/helpers.py):
Added regex utility to extract table prefixes (e.g., Table A).
Implemented headers_similar which uses Jaccard similarity metrics to compare columns and recognize continuation tables.
Standardized table title cleanups.
PDF Processor (Task/extractor/pdf_processor.py):
Standardized digital vs scanned page checks based on character count thresholds.
OCR Processor (Task/extractor/ocr_processor.py):
Implemented page-to-image rendering via pdfplumber's native renderer (pypdfium2).
Implemented OCR text extraction via pytesseract.
Built a custom whitespace-aligned table parser to extract tables from OCR text layouts.
Table Extractor (Task/extractor/table_extractor.py):
Implemented dual-method digital table extraction:
Uses pdfplumber for bordered tables.
Falls back to camelot in stream mode for borderless tables.
Built robust table title extraction by cropping and reading the page area just above the table bounding boxes.
Table Merger (Task/extractor/table_merger.py):
Added table consolidation to merge consecutive page segments that belong to the same logical table.
Automatically detects and skips repeated headers.
Data Cleaner (Task/extractor/data_cleaner.py):
Cleans all cells, replaces internal carriage returns with spaces, normalizes column labels, and drops empty rows.
Exporter (Task/extractor/exporter.py):
Created handlers to export results to JSON, individual CSVs per table, and a consolidated multi-sheet Excel workbook.
CLI Entry Point (main.py):
Standardized argument parsing (--input and --output), pipeline execution flow, error handling, logging, and target folders.
Verification & Outputs
We executed the orchestrator using:

bash

python main.py --input Task/docs --output Task/output
All 3 sample documents were processed perfectly:

doc_01.pdf (Digital, Bordered):
Correctly extracted table Table A: Monthly Funnel Summary with 4 columns and 4 rows of data.
Outputs: 
doc_01_tables.json
, 
doc_01_tables.xlsx
, and CSV.
doc_02.pdf (Digital, Borderless/Whitespace Aligned):
Correctly triggered Camelot stream mode extraction.
Correctly parsed the table title Table B: Payments and ignored other text blocks.
Outputs: 
doc_02_tables.json
, 
doc_02_tables.xlsx
, and CSV.
doc_03.pdf (Digital, Multi-page Table):
Processed 2 pages containing segments of Table C: Ledger.
Identified that Page 2 was a continuation of Page 1.
Consolidate both segments into a single logical table, removing the repeated header on page 2.
Outputs: 
doc_03_tables.json
, 
doc_03_tables.xlsx
, and CSV.