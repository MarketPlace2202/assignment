# 📑 PDF Table Extraction Pipeline

A modular and robust Python command-line application that automatically extracts **only** tabular data from PDF files. It handles digital bordered, digital borderless, and scanned documents, cleans the columns/cells, detects multi-page tables, and exports them in JSON, CSV, and Excel formats.

---

## 🧭 Functional Requirements

1. **Read PDF page by page** to isolate layout boundaries.
2. **Determine whether the page is digital or scanned** to dynamically route the data flow.
3. **Use `pdfplumber` or `Camelot`** to detect and parse digital tables.
4. **Utilize Tesseract OCR** for image-based scanned pages.
5. **Extract rows, columns, and cell values** with high precision.
6. **Merge multi-page table continuations** based on header similarities.
7. **Export tables** to clean JSON, CSV, and Excel spreadsheets.
8. **Ignore all narrative noise**, headers, footers, page numbers, and unrelated text blocks.

---

## 🏗️ Architecture Blueprint

```
                     main.py
                        │
                        ▼
               pdf_processor.py
                        │
           ┌────────────┴────────────┐
           ▼                         ▼
      Digital PDF              Scanned PDF
           │                         │
           ▼                         ▼
   table_extractor.py         ocr_processor.py
           │                         │
           └────────────┬────────────┘
                        ▼
                 table_merger.py
                        ▼
                 data_cleaner.py
                        ▼
                  exporter.py
                        ▼
               JSON / CSV / Excel
```

---

## 📂 Project Structure

```bash
.
├── README.md                 # Project architecture, instructions, & walkthroughs
├── main.py                   # CLI Orchestrator and entry point
├── test_pdf_processor.py     # Component testing script
├── .gitignore                # Excludes virtual environments and build cache
└── Task/
    ├── docs/                 # Source PDF documents
    │   ├── Interview_Task.pdf
    │   ├── doc_01.pdf
    │   ├── doc_02.pdf
    │   └── doc_03.pdf
    ├── extractor/            # Table extraction pipeline modules
    │   ├── pdf_processor.py
    │   ├── table_extractor.py
    │   ├── ocr_processor.py
    │   ├── table_merger.py
    │   ├── data_cleaner.py
    │   └── exporter.py
    ├── input/
    ├── output/               # Exported files (JSON, CSV, XLSX)
    ├── requirements.txt      # Python dependencies
    └── utility/              # Helpers and logging utilities
        ├── helpers.py
        └── logger.py
```

---

## 🧩 Module Blueprint & Responsibilities

### 1. 📄 [pdf_processor.py](file:///Users/niraj/Downloads/assignment/Task/extractor/pdf_processor.py)
* **Responsibility**:
  * Opens and closes the PDF file streams safely.
  * Reads pages and extracts raw digital text.
  * Classifies pages as **Digital** or **Scanned** (checks if character density is zero).

### 2. 📊 [table_extractor.py](file:///Users/niraj/Downloads/assignment/Task/extractor/table_extractor.py)
* **Responsibility**:
  * Detects and extracts tables from digital pages.
  * Employs `pdfplumber` line-grid algorithms to extract bordered tables.
  * Employs `camelot` stream parsing to extract borderless, whitespace-aligned tables.
  * Resolves table captions and titles by checking the region directly above the table.

### 3. 🔍 [ocr_processor.py](file:///Users/niraj/Downloads/assignment/Task/extractor/ocr_processor.py)
* **Responsibility**:
  * Handles image-based scanned pages.
  * Converts PDF pages into high-DPI image buffers natively via `pypdfium2`.
  * Runs Tesseract OCR on page layouts (`--psm 6`) and parses whitespace-aligned columns.

---

## 🚶‍♂️ Project Walkthrough

We have successfully implemented a complete, modular PDF Table Extraction pipeline from scratch. The pipeline supports both digital (bordered and borderless) and scanned PDF documents, and includes features like table continuation detection across pages, header normalization, and multi-format exports.

### 🛠️ Changes Implemented
* **Helper Utilities ([helpers.py](file:///Users/niraj/Downloads/assignment/Task/utility/helpers.py))**:
  * Added regex utility to extract table prefixes (e.g., `Table A`).
  * Implemented `headers_similar` using Jaccard similarity to link continuous split tables.
  * Created table title cleanups.
* **PDF Classifier ([pdf_processor.py](file:///Users/niraj/Downloads/assignment/Task/extractor/pdf_processor.py))**:
  * Added scanned-page classification checks based on character count thresholds.
* **OCR Module ([ocr_processor.py](file:///Users/niraj/Downloads/assignment/Task/extractor/ocr_processor.py))**:
  * Rendered pages directly to PIL Images via `pypdfium2` / `pdfplumber` without requiring external binaries (`poppler`).
  * Structured layout text-table parsing from pytesseract results.
* **Digital Table Extractor ([table_extractor.py](file:///Users/niraj/Downloads/assignment/Task/extractor/table_extractor.py))**:
  * Added bordered (`pdfplumber`) and borderless (`camelot`) table extraction.
  * Added automatic coordinate mapping between pdfplumber and Camelot spaces to crop and retrieve table captions.
* **Consolidation engine ([table_merger.py](file:///Users/niraj/Downloads/assignment/Task/extractor/table_merger.py))**:
  * Automatically merges consecutive page segments belonging to the same logical table.
  * Identifies and filters out duplicate header rows.
* **Data Sanitizer ([data_cleaner.py](file:///Users/niraj/Downloads/assignment/Task/extractor/data_cleaner.py))**:
  * Strips spaces, flattens line breaks in cell entries, and removes empty rows.
* **Exporter Module ([exporter.py](file:///Users/niraj/Downloads/assignment/Task/extractor/exporter.py))**:
  * Created formats for JSON outputs, CSV directories, and multi-sheet Excel workbooks (`openpyxl` engine).
* **CLI Entrypoint ([main.py](file:///Users/niraj/Downloads/assignment/main.py))**:
  * Added CLI parameters (`--input` and `--output`), pipeline integration, error logging, and target directories.

---

## 🧪 Verification & Output

Run the extraction pipeline:
```bash
python main.py --input Task/docs --output Task/output
```

All 3 sample documents were processed perfectly:

### 1. `doc_01.pdf` (Digital, Bordered)
* **Status**: Correctly extracted bordered table `Table A: Monthly Funnel Summary` (4 columns, 4 data rows).
* **Outputs**:
  * [doc_01_tables.json](file:///Users/niraj/Downloads/assignment/Task/output/doc_01_tables.json)
  * [doc_01_tables.xlsx](file:///Users/niraj/Downloads/assignment/Task/output/doc_01_tables.xlsx)
  * `doc_01_table_a__monthly_funnel_summary_table_1.csv`

### 2. `doc_02.pdf` (Digital, Borderless / Whitespace Aligned)
* **Status**: Correctly triggered Camelot stream mode extraction. Correctly parsed the table title `Table B: Payments` and ignored narrative text blocks.
* **Outputs**:
  * [doc_02_tables.json](file:///Users/niraj/Downloads/assignment/Task/output/doc_02_tables.json)
  * [doc_02_tables.xlsx](file:///Users/niraj/Downloads/assignment/Task/output/doc_02_tables.xlsx)
  * `doc_02_table_b__payments_table_1.csv`

### 3. `doc_03.pdf` (Digital, Multi-page Table)
* **Status**: Processed 2 pages containing segments of `Table C: Ledger`. Identified page 2 as a continuation of page 1. Consolidated them into a single table structure and stripped repeated column labels.
* **Outputs**:
  * [doc_03_tables.json](file:///Users/niraj/Downloads/assignment/Task/output/doc_03_tables.json)
  * [doc_03_tables.xlsx](file:///Users/niraj/Downloads/assignment/Task/output/doc_03_tables.xlsx)
  * `doc_03_table_c__ledger__page_1_of_2_table_1.csv`