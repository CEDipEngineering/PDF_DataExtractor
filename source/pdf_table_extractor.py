# %% [markdown]
# # PDF Table Extractor
# 
# This script parses PDF files in the assets folder and extracts all tabular data into a well-structured format.
# It maintains both the raw text and structured table data in a pandas DataFrame.

# %% [markdown]
# ## Import Required Libraries

# %%
import os
import pandas as pd
import numpy as np
from pathlib import Path
import re
from typing import List, Dict, Any, Tuple
import json
from datetime import datetime

# PDF processing libraries
import PyPDF2
import pdfplumber
import tabula
import camelot

# %% [markdown]
# ## Configuration and Setup

# %%
# Configuration
# Get the directory where this script is located
SCRIPT_DIR = Path(__file__).parent
ASSETS_DIR = SCRIPT_DIR.parent / "assets"
OUTPUT_DIR = SCRIPT_DIR.parent / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

# Supported PDF processing methods
PROCESSING_METHODS = {
    'pdfplumber': 'Extracts text and tables using pdfplumber',
    'tabula': 'Extracts tables using tabula-py',
    'camelot': 'Extracts tables using camelot-py',
    'pypdf2': 'Extracts raw text using PyPDF2'
}

# %% [markdown]
# ## Helper Functions

# %%
def get_pdf_files(directory: Path) -> List[Path]:
    """
    Get all PDF files from the specified directory.
    
    Args:
        directory (Path): Directory to search for PDF files
        
    Returns:
        List[Path]: List of PDF file paths
    """
    pdf_files = list(directory.glob("*.pdf"))
    print(f"Found {len(pdf_files)} PDF files:")
    for pdf_file in pdf_files:
        print(f"  - {pdf_file.name}")
    return pdf_files

def extract_text_with_pypdf2(pdf_path: Path) -> Dict[str, Any]:
    """
    Extract raw text from PDF using PyPDF2.
    
    Args:
        pdf_path (Path): Path to PDF file
        
    Returns:
        Dict[str, Any]: Dictionary containing extracted text and metadata
    """
    try:
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            
            text_content = []
            page_info = []
            
            for page_num, page in enumerate(pdf_reader.pages):
                text = page.extract_text()
                text_content.append(text)
                page_info.append({
                    'page_number': page_num + 1,
                    'text_length': len(text),
                    'has_text': bool(text.strip())
                })
            
            return {
                'method': 'pypdf2',
                'total_pages': len(pdf_reader.pages),
                'text_content': text_content,
                'page_info': page_info,
                'raw_text': '\n'.join(text_content)
            }
    except Exception as e:
        print(f"Error extracting text with PyPDF2 from {pdf_path}: {e}")
        return {'method': 'pypdf2', 'error': str(e)}

def extract_tables_with_pdfplumber(pdf_path: Path) -> Dict[str, Any]:
    """
    Extract tables from PDF using pdfplumber.
    
    Args:
        pdf_path (Path): Path to PDF file
        
    Returns:
        Dict[str, Any]: Dictionary containing extracted tables and metadata
    """
    try:
        tables_data = []
        text_content = []
        
        with pdfplumber.open(pdf_path) as pdf:
            for page_num, page in enumerate(pdf.pages):
                # Extract text
                text = page.extract_text()
                text_content.append(text)
                
                # Extract tables
                tables = page.extract_tables()
                
                for table_num, table in enumerate(tables):
                    if table and any(any(cell for cell in row) for row in table):
                        # Convert table to DataFrame for easier processing
                        df_table = pd.DataFrame(table)
                        
                        # Clean up the table
                        df_table = df_table.replace('', np.nan)
                        df_table = df_table.dropna(how='all')
                        df_table = df_table.dropna(axis=1, how='all')
                        
                        if not df_table.empty:
                            tables_data.append({
                                'page_number': page_num + 1,
                                'table_number': table_num + 1,
                                'table_data': df_table.to_dict('records'),
                                'table_shape': df_table.shape,
                                'table_markdown': df_table.to_markdown(index=False)
                            })
        
        return {
            'method': 'pdfplumber',
            'total_pages': len(text_content),
            'total_tables': len(tables_data),
            'tables': tables_data,
            'text_content': text_content,
            'raw_text': '\n'.join(text_content)
        }
    except Exception as e:
        print(f"Error extracting tables with pdfplumber from {pdf_path}: {e}")
        return {'method': 'pdfplumber', 'error': str(e)}

def extract_tables_with_tabula(pdf_path: Path) -> Dict[str, Any]:
    """
    Extract tables from PDF using tabula-py.
    
    Args:
        pdf_path (Path): Path to PDF file
        
    Returns:
        Dict[str, Any]: Dictionary containing extracted tables and metadata
    """
    try:
        tables_data = []
        
        # Extract tables from all pages
        tables = tabula.read_pdf(str(pdf_path), pages='all', multiple_tables=True)
        
        for page_num, page_tables in enumerate(tables):
            for table_num, table in enumerate(page_tables):
                if not table.empty:
                    # Clean up the table
                    table = table.replace('', np.nan)
                    table = table.dropna(how='all')
                    table = table.dropna(axis=1, how='all')
                    
                    if not table.empty:
                        tables_data.append({
                            'page_number': page_num + 1,
                            'table_number': table_num + 1,
                            'table_data': table.to_dict('records'),
                            'table_shape': table.shape,
                            'table_markdown': table.to_markdown(index=False)
                        })
        
        return {
            'method': 'tabula',
            'total_tables': len(tables_data),
            'tables': tables_data
        }
    except Exception as e:
        print(f"Error extracting tables with tabula from {pdf_path}: {e}")
        return {'method': 'tabula', 'error': str(e)}

def extract_tables_with_camelot(pdf_path: Path) -> Dict[str, Any]:
    """
    Extract tables from PDF using camelot-py.
    
    Args:
        pdf_path (Path): Path to PDF file
        
    Returns:
        Dict[str, Any]: Dictionary containing extracted tables and metadata
    """
    try:
        tables_data = []
        
        # Extract tables using camelot
        tables = camelot.read_pdf(str(pdf_path), pages='all')
        
        for table_num, table in enumerate(tables):
            if not table.df.empty:
                # Clean up the table
                df_table = table.df.replace('', np.nan)
                df_table = df_table.dropna(how='all')
                df_table = df_table.dropna(axis=1, how='all')
                
                if not df_table.empty:
                    tables_data.append({
                        'page_number': table.parsing_report['page'],
                        'table_number': table_num + 1,
                        'table_data': df_table.to_dict('records'),
                        'table_shape': df_table.shape,
                        'table_markdown': df_table.to_markdown(index=False),
                        'accuracy': table.parsing_report['accuracy'],
                        'whitespace': table.parsing_report['whitespace']
                    })
        
        return {
            'method': 'camelot',
            'total_tables': len(tables_data),
            'tables': tables_data
        }
    except Exception as e:
        print(f"Error extracting tables with camelot from {pdf_path}: {e}")
        return {'method': 'camelot', 'error': str(e)}

def clean_table_data(table_data: List[Dict]) -> List[Dict]:
    """
    Clean and standardize table data.
    
    Args:
        table_data (List[Dict]): Raw table data
        
    Returns:
        List[Dict]: Cleaned table data
    """
    cleaned_tables = []
    
    for table in table_data:
        # Convert table data to DataFrame for cleaning
        df = pd.DataFrame(table['table_data'])
        
        # Remove completely empty rows and columns
        df = df.dropna(how='all')
        df = df.dropna(axis=1, how='all')
        
        # Clean cell values
        df = df.applymap(lambda x: str(x).strip() if pd.notna(x) else '')
        
        # Update table info
        cleaned_table = table.copy()
        cleaned_table['table_data'] = df.to_dict('records')
        cleaned_table['table_shape'] = df.shape
        cleaned_table['table_markdown'] = df.to_markdown(index=False)
        
        cleaned_tables.append(cleaned_table)
    
    return cleaned_tables

def create_markdown_summary(pdf_results: List[Dict]) -> str:
    """
    Create a comprehensive markdown summary of all extracted data.
    
    Args:
        pdf_results (List[Dict]): List of PDF processing results
        
    Returns:
        str: Markdown formatted summary
    """
    markdown_content = []
    
    # Header
    markdown_content.append("# PDF Data Extraction Summary")
    markdown_content.append(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    markdown_content.append("")
    
    # Summary statistics
    total_files = len(pdf_results)
    total_tables = sum(len(result.get('tables', [])) for result in pdf_results)
    total_pages = sum(result.get('total_pages', 0) for result in pdf_results)
    
    markdown_content.append("## Summary Statistics")
    markdown_content.append(f"- **Total PDF files processed**: {total_files}")
    markdown_content.append(f"- **Total tables extracted**: {total_tables}")
    markdown_content.append(f"- **Total pages processed**: {total_pages}")
    markdown_content.append("")
    
    # Process each PDF file
    for pdf_result in pdf_results:
        pdf_name = pdf_result['pdf_name']
        markdown_content.append(f"## {pdf_name}")
        markdown_content.append("")
        
        # File information
        markdown_content.append("### File Information")
        markdown_content.append(f"- **Processing methods used**: {', '.join(pdf_result['methods_used'])}")
        markdown_content.append(f"- **Total pages**: {pdf_result.get('total_pages', 'N/A')}")
        markdown_content.append(f"- **Total tables extracted**: {len(pdf_result.get('tables', []))}")
        markdown_content.append("")
        
        # Raw text summary
        if 'raw_text' in pdf_result:
            text_length = len(pdf_result['raw_text'])
            markdown_content.append("### Raw Text Summary")
            markdown_content.append(f"- **Total characters**: {text_length:,}")
            markdown_content.append(f"- **Text preview**: {pdf_result['raw_text'][:500]}...")
            markdown_content.append("")
        
        # Tables
        tables = pdf_result.get('tables', [])
        if tables:
            markdown_content.append("### Extracted Tables")
            markdown_content.append("")
            
            for i, table in enumerate(tables, 1):
                markdown_content.append(f"#### Table {i}")
                markdown_content.append(f"- **Page**: {table['page_number']}")
                markdown_content.append(f"- **Shape**: {table['table_shape']}")
                if 'accuracy' in table:
                    markdown_content.append(f"- **Accuracy**: {table['accuracy']:.2f}%")
                markdown_content.append("")
                markdown_content.append("```markdown")
                markdown_content.append(table['table_markdown'])
                markdown_content.append("```")
                markdown_content.append("")
        
        markdown_content.append("---")
        markdown_content.append("")
    
    return '\n'.join(markdown_content)

# %% [markdown]
# ## Main Processing Function

# %%
def process_pdf_files(pdf_files: List[Path]) -> pd.DataFrame:
    """
    Process all PDF files and extract tabular data.
    
    Args:
        pdf_files (List[Path]): List of PDF file paths
        
    Returns:
        pd.DataFrame: DataFrame containing all extracted data
    """
    all_results = []
    
    for pdf_file in pdf_files:
        print(f"\nProcessing: {pdf_file.name}")
        
        pdf_result = {
            'pdf_name': pdf_file.name,
            'pdf_path': str(pdf_file),
            'file_size_mb': pdf_file.stat().st_size / (1024 * 1024),
            'methods_used': [],
            'tables': [],
            'raw_text': '',
            'total_pages': 0,
            'processing_errors': []
        }
        
        # Extract text with PyPDF2
        print("  - Extracting text with PyPDF2...")
        pypdf2_result = extract_text_with_pypdf2(pdf_file)
        if 'error' not in pypdf2_result:
            pdf_result['raw_text'] = pypdf2_result.get('raw_text', '')
            pdf_result['total_pages'] = pypdf2_result.get('total_pages', 0)
            pdf_result['methods_used'].append('pypdf2')
        else:
            pdf_result['processing_errors'].append(f"PyPDF2: {pypdf2_result['error']}")
        
        # Extract tables with pdfplumber
        print("  - Extracting tables with pdfplumber...")
        pdfplumber_result = extract_tables_with_pdfplumber(pdf_file)
        if 'error' not in pdfplumber_result:
            pdf_result['methods_used'].append('pdfplumber')
            if 'tables' in pdfplumber_result:
                pdf_result['tables'].extend(pdfplumber_result['tables'])
        else:
            pdf_result['processing_errors'].append(f"pdfplumber: {pdfplumber_result['error']}")
        
        # Extract tables with tabula
        print("  - Extracting tables with tabula...")
        tabula_result = extract_tables_with_tabula(pdf_file)
        if 'error' not in tabula_result:
            pdf_result['methods_used'].append('tabula')
            if 'tables' in tabula_result:
                pdf_result['tables'].extend(tabula_result['tables'])
        else:
            pdf_result['processing_errors'].append(f"tabula: {tabula_result['error']}")
        
        # Extract tables with camelot
        print("  - Extracting tables with camelot...")
        camelot_result = extract_tables_with_camelot(pdf_file)
        if 'error' not in camelot_result:
            pdf_result['methods_used'].append('camelot')
            if 'tables' in camelot_result:
                pdf_result['tables'].extend(camelot_result['tables'])
        else:
            pdf_result['processing_errors'].append(f"camelot: {camelot_result['error']}")
        
        # Clean and deduplicate tables
        if pdf_result['tables']:
            pdf_result['tables'] = clean_table_data(pdf_result['tables'])
            print(f"  - Found {len(pdf_result['tables'])} tables")
        
        all_results.append(pdf_result)
    
    # Convert to DataFrame
    df_results = pd.DataFrame(all_results)
    
    return df_results

# %% [markdown]
# ## Execute the Processing

# %%
# Get PDF files
pdf_files = get_pdf_files(ASSETS_DIR)

if not pdf_files:
    print("No PDF files found in assets directory!")
else:
    # Process all PDF files
    print("\n" + "="*50)
    print("STARTING PDF PROCESSING")
    print("="*50)
    
    df_results = process_pdf_files(pdf_files)
    
    # Create markdown summary
    markdown_summary = create_markdown_summary(df_results.to_dict('records'))
    
    # Save results
    output_file = OUTPUT_DIR / "pdf_extraction_results.md"
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(markdown_summary)
    
    # Save DataFrame
    df_results.to_csv(OUTPUT_DIR / "pdf_extraction_results.csv", index=False)
    df_results.to_json(OUTPUT_DIR / "pdf_extraction_results.json", orient='records', indent=2)
    
    print(f"\nResults saved to:")
    print(f"  - {output_file}")
    print(f"  - {OUTPUT_DIR / 'pdf_extraction_results.csv'}")
    print(f"  - {OUTPUT_DIR / 'pdf_extraction_results.json'}")

# %% [markdown]
# ## Display Results Summary

# %%
if 'df_results' in locals():
    print("\n" + "="*50)
    print("PROCESSING SUMMARY")
    print("="*50)
    
    print(f"\nTotal PDF files processed: {len(df_results)}")
    print(f"Total tables extracted: {sum(len(tables) for tables in df_results['tables'])}")
    print(f"Total pages processed: {sum(df_results['total_pages'])}")
    
    print("\nFiles processed:")
    for _, row in df_results.iterrows():
        print(f"  - {row['pdf_name']}: {len(row['tables'])} tables, {row['total_pages']} pages")
    
    print("\nProcessing methods used:")
    all_methods = set()
    for methods in df_results['methods_used']:
        all_methods.update(methods)
    for method in all_methods:
        print(f"  - {method}")
    
    # Display first few tables as example
    print("\nExample tables:")
    for _, row in df_results.iterrows():
        if row['tables']:
            print(f"\n{row['pdf_name']} - Table 1:")
            print(row['tables'][0]['table_markdown'])
            break

# %% [markdown]
# ## Data Access Examples

# %%
if 'df_results' in locals():
    print("\n" + "="*50)
    print("DATA ACCESS EXAMPLES")
    print("="*50)
    
    # Example 1: Get all tables from a specific PDF
    print("\n1. All tables from first PDF:")
    first_pdf = df_results.iloc[0]
    print(f"PDF: {first_pdf['pdf_name']}")
    print(f"Number of tables: {len(first_pdf['tables'])}")
    
    # Example 2: Get raw text from a PDF
    print("\n2. Raw text preview from first PDF:")
    raw_text = first_pdf['raw_text']
    print(f"Text length: {len(raw_text):,} characters")
    print(f"Preview: {raw_text[:200]}...")
    
    # Example 3: Find tables with specific characteristics
    print("\n3. Tables with more than 5 rows:")
    large_tables = []
    for _, row in df_results.iterrows():
        for table in row['tables']:
            if table['table_shape'][0] > 5:
                large_tables.append({
                    'pdf': row['pdf_name'],
                    'page': table['page_number'],
                    'shape': table['table_shape']
                })
    
    for table_info in large_tables[:3]:  # Show first 3
        print(f"  - {table_info['pdf']} (page {table_info['page']}): {table_info['shape']}")

# %% [markdown]
# ## Export Individual Table Data

# %%
if 'df_results' in locals():
    print("\n" + "="*50)
    print("EXPORTING INDIVIDUAL TABLE DATA")
    print("="*50)
    
    # Create a separate DataFrame for all tables
    all_tables = []
    
    for _, row in df_results.iterrows():
        for table in row['tables']:
            table_info = {
                'pdf_name': row['pdf_name'],
                'page_number': table['page_number'],
                'table_number': table['table_number'],
                'table_shape': table['table_shape'],
                'table_markdown': table['table_markdown'],
                'table_data': table['table_data']
            }
            all_tables.append(table_info)
    
    df_all_tables = pd.DataFrame(all_tables)
    
    # Save individual tables
    tables_output_dir = OUTPUT_DIR / "individual_tables"
    tables_output_dir.mkdir(exist_ok=True)
    
    for i, table_row in df_all_tables.iterrows():
        # Save as markdown
        md_file = tables_output_dir / f"table_{i+1:03d}_{table_row['pdf_name'].replace('.pdf', '')}_p{table_row['page_number']}.md"
        with open(md_file, 'w', encoding='utf-8') as f:
            f.write(f"# Table from {table_row['pdf_name']}\n")
            f.write(f"Page: {table_row['page_number']}\n")
            f.write(f"Shape: {table_row['table_shape']}\n\n")
            f.write(table_row['table_markdown'])
        
        # Save as CSV
        csv_file = tables_output_dir / f"table_{i+1:03d}_{table_row['pdf_name'].replace('.pdf', '')}_p{table_row['page_number']}.csv"
        df_table = pd.DataFrame(table_row['table_data'])
        df_table.to_csv(csv_file, index=False)
    
    # Save all tables summary
    df_all_tables.to_csv(OUTPUT_DIR / "all_tables_summary.csv", index=False)
    
    print(f"Exported {len(df_all_tables)} individual tables to {tables_output_dir}")
    print(f"All tables summary saved to: {OUTPUT_DIR / 'all_tables_summary.csv'}")

print("\nProcessing complete!") 