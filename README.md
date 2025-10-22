# Hugo Gene Patent Search Application

A Python Shiny web application for searching patents and antibody information related to HUGO Gene Nomenclature Committee (HGNC) genes.

## Features

- **Gene Selection**: Browse and select from official HGNC gene symbols
- **Automatic Synonym Lookup**: Retrieves gene synonyms and previous symbols from HGNC
- **Patent Search**: Searches for patents related to the selected gene and its synonyms
- **Antibody Information**: Finds information about antibodies that bind to the selected gene
- **Interactive UI**: Clean, responsive interface with tabbed navigation
- **Caching**: Intelligent caching of gene data to improve performance

## Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Setup

1. Clone or download this repository:
```bash
cd Test-claude
```

2. Install required dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Running the Application

Start the Shiny application:

```bash
shiny run app.py
```

Or with specific host and port:

```bash
shiny run app.py --host 0.0.0.0 --port 8000
```

The application will start and provide a URL (typically `http://127.0.0.1:8000`).

### Using the Application

1. **Select a Gene**: Choose a gene from the dropdown menu in the sidebar
2. **View Gene Information**: Gene details including synonyms appear in the sidebar
3. **Search Patents**: Click the "Search Patents" button to initiate the search
4. **View Results**:
   - Switch to the "Search Results" tab to see patent and antibody results
   - Visit the "Gene Details" tab for comprehensive gene information
   - Check the "About" tab for application information

## Application Structure

```
Test-claude/
├── app.py                      # Main Shiny application
├── modules/
│   ├── __init__.py            # Package initialization
│   ├── gene_data.py           # Gene data management (HGNC API)
│   └── patent_search.py       # Patent and antibody search
├── requirements.txt           # Python dependencies
├── README.md                  # This file
└── gene_cache.json           # Generated cache file (auto-created)
```

## Architecture

### Component Overview

1. **app.py**: Main application file containing:
   - UI definition with sidebar layout and tabbed interface
   - Server logic with reactive programming
   - Event handlers for user interactions

2. **modules/gene_data.py**: Gene data management:
   - `GeneDataManager`: Fetches gene information from HGNC REST API
   - Handles caching to minimize API calls
   - Provides fallback gene list for offline use

3. **modules/patent_search.py**: Search functionality:
   - `PatentSearcher`: Performs patent and antibody searches
   - Constructs intelligent search queries using gene synonyms
   - Aggregates results from multiple sources

### Key Technologies

- **Shiny for Python**: Reactive web framework
- **HGNC REST API**: Official Hugo gene nomenclature data
- **httpx**: Async HTTP client for API requests
- **asyncio**: Asynchronous programming support

## Shiny Best Practices Implemented

1. **Reactive Programming**: Uses `reactive.Value` and `reactive.Effect` for state management
2. **Async Operations**: All API calls are asynchronous for better performance
3. **Error Handling**: Comprehensive try-catch blocks with user notifications
4. **Loading States**: Visual feedback during searches with spinners
5. **Modular Design**: Separated concerns into distinct modules
6. **Caching**: Reduces API calls and improves response time
7. **User Feedback**: Clear notifications for actions and errors
8. **Responsive UI**: Clean layout with Bootstrap components

## Data Sources

- **Gene Data**: HGNC (Hugo Gene Nomenclature Committee) REST API
  - URL: https://rest.genenames.org
  - Documentation: https://www.genenames.org/help/rest/

- **Patent Search**: Multiple sources including:
  - Google Patents (https://patents.google.com)
  - USPTO (United States Patent and Trademark Office)
  - EPO Espacenet (European Patent Office)

- **Antibody Information**:
  - IEDB (Immune Epitope Database)
  - PubMed literature searches

## Extending the Application

### Adding Real Patent API Integration

To integrate with actual patent databases, modify `modules/patent_search.py`:

1. **Google Patents Public Datasets** (BigQuery):
   - Add `google-cloud-bigquery` to requirements.txt
   - Implement BigQuery client in patent_search.py

2. **USPTO API**:
   - Use the PatentsView API (https://patentsview.org/apis/api-query-language)
   - Add API endpoint calls in `_search_patents` method

3. **Lens.org API**:
   - Sign up for API access at lens.org
   - Implement authentication and query methods

### Adding More Gene Data Sources

You can extend gene information by integrating additional APIs:
- NCBI Gene Database
- Ensembl REST API
- UniProt API

## Troubleshooting

### Issue: Gene list not loading
- Check internet connection
- Verify HGNC API is accessible: https://rest.genenames.org
- Fallback list will be used if API is unavailable

### Issue: Search returns demo results
- The current implementation provides demo results and links to patent databases
- To get real results, integrate with patent APIs (see "Extending the Application")

### Issue: Slow performance
- Gene data is cached after first load
- Ensure `gene_cache.json` has write permissions
- Consider increasing cache size or pre-loading common genes

## License

This application is provided as-is for educational and research purposes.

## Contributing

To contribute to this project:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## Support

For issues or questions:
- Check the "About" tab in the application
- Review the HGNC API documentation
- Consult Shiny for Python documentation: https://shiny.posit.co/py/

## Acknowledgments

- HUGO Gene Nomenclature Committee (HGNC) for gene data
- Posit for Shiny for Python framework
- Patent databases for patent information access
