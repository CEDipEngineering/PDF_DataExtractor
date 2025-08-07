# PDF Data Extractor

A comprehensive Python script with Jupyter notebook annotations that parses PDF files and extracts all tabular data into a well-structured format. The script maintains both raw text and structured table data in a pandas DataFrame.

## Features

- **Multiple PDF Processing Methods**: Uses PyPDF2, pdfplumber, tabula-py, and camelot-py for robust table extraction
- **Comprehensive Data Extraction**: Extracts both raw text and structured table data
- **Well-Structured Output**: Organizes data into pandas DataFrames with markdown formatting
- **Multiple Export Formats**: Saves results as CSV, JSON, and markdown files
- **Individual Table Export**: Exports each table as separate markdown and CSV files
- **Error Handling**: Robust error handling for different PDF formats and structures

## Installation

1. Clone this repository:
```bash
git clone <repository-url>
cd PDF_DataExtractor
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Running the Script

1. Place your PDF files in the `assets/` directory
2. Run the script:
```bash
cd source
python pdf_table_extractor.py
```

### Jupyter Notebook

You can also run the script as a Jupyter notebook:
```bash
jupyter notebook pdf_table_extractor.py
```

## Output Structure

The script generates the following outputs in the `output/` directory:

- `pdf_extraction_results.md` - Comprehensive markdown summary
- `pdf_extraction_results.csv` - Main results as CSV
- `pdf_extraction_results.json` - Main results as JSON
- `all_tables_summary.csv` - Summary of all extracted tables
- `individual_tables/` - Directory containing individual table files

### Individual Table Files

Each extracted table is saved as:
- `table_XXX_[pdf_name]_p[page].md` - Markdown format
- `table_XXX_[pdf_name]_p[page].csv` - CSV format

## Data Structure

The main DataFrame contains the following columns:

- `pdf_name`: Name of the PDF file
- `pdf_path`: Full path to the PDF file
- `file_size_mb`: File size in MB
- `methods_used`: List of processing methods that succeeded
- `tables`: List of extracted tables with metadata
- `raw_text`: Complete raw text from the PDF
- `total_pages`: Number of pages in the PDF
- `processing_errors`: List of any processing errors

### Table Structure

Each table contains:
- `page_number`: Page where the table was found
- `table_number`: Sequential table number on that page
- `table_data`: Raw table data as list of dictionaries
- `table_shape`: Dimensions of the table (rows, columns)
- `table_markdown`: Table formatted as markdown
- `accuracy`: Extraction accuracy (for camelot method)
- `whitespace`: Whitespace percentage (for camelot method)

## Processing Methods

The script uses multiple methods to ensure comprehensive extraction:

1. **PyPDF2**: Extracts raw text from PDFs
2. **pdfplumber**: Extracts both text and tables with high accuracy
3. **tabula-py**: Specialized table extraction using tabula
4. **camelot-py**: Advanced table extraction with accuracy metrics

## Example Usage

```python
# Access raw text from a PDF
raw_text = df_results.iloc[0]['raw_text']

# Access all tables from a PDF
tables = df_results.iloc[0]['tables']

# Get a specific table as markdown
table_markdown = tables[0]['table_markdown']

# Get table data as pandas DataFrame
table_df = pd.DataFrame(tables[0]['table_data'])
```

## Requirements

- Python 3.8+
- See `requirements.txt` for complete list of dependencies

## Troubleshooting

### Common Issues

1. **Ghostscript not found**: Install Ghostscript on your system
   - macOS: `brew install ghostscript`
   - Ubuntu: `sudo apt-get install ghostscript`
   - Windows: Download from Ghostscript website

2. **Java not found**: tabula-py requires Java
   - Install Java Runtime Environment (JRE)

3. **OpenCV issues**: Install system dependencies
   - Ubuntu: `sudo apt-get install libgl1-mesa-glx`

### PDF Compatibility

- Works with most PDF formats
- Best results with text-based PDFs
- Scanned PDFs may require OCR preprocessing

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.