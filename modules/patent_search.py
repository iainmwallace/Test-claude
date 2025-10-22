"""
Patent Search Module
Handles searching for patents and antibody information related to genes
"""

import httpx
import asyncio
from typing import Dict, List
from urllib.parse import quote_plus


class PatentSearcher:
    """
    Searches for patents and antibody information related to genes
    Uses multiple search strategies to find relevant information
    """

    def __init__(self):
        self.timeout = 30.0

    async def search_gene_patents_async(
        self,
        gene_symbol: str,
        synonyms: List[str] = None,
        prev_symbols: List[str] = None
    ) -> Dict:
        """
        Search for patents related to a gene and its synonyms

        Args:
            gene_symbol: Primary gene symbol
            synonyms: List of gene synonyms
            prev_symbols: List of previous gene symbols

        Returns:
            Dictionary containing patent and antibody results
        """
        synonyms = synonyms or []
        prev_symbols = prev_symbols or []

        # Combine all gene names
        all_names = [gene_symbol] + synonyms + prev_symbols
        # Remove duplicates while preserving order
        all_names = list(dict.fromkeys(filter(None, all_names)))

        # Limit to most relevant names (primary + top 3 synonyms)
        search_names = all_names[:4]

        # Perform searches in parallel
        patent_results, antibody_results = await asyncio.gather(
            self._search_patents(search_names),
            self._search_antibodies(gene_symbol, search_names),
            return_exceptions=True
        )

        # Handle exceptions
        if isinstance(patent_results, Exception):
            print(f"Patent search error: {patent_results}")
            patent_results = []

        if isinstance(antibody_results, Exception):
            print(f"Antibody search error: {antibody_results}")
            antibody_results = []

        return {
            'patents': patent_results,
            'antibodies': antibody_results,
            'search_terms': search_names
        }

    async def _search_patents(self, gene_names: List[str]) -> List[Dict]:
        """
        Search for patents using multiple gene names

        Args:
            gene_names: List of gene name variants

        Returns:
            List of patent results
        """
        results = []

        # Build search queries
        queries = []

        # Query 1: Gene + patent
        for gene in gene_names[:2]:  # Use top 2 names
            queries.append(f"{gene} gene patent")

        # Query 2: Gene + therapeutic
        if gene_names:
            queries.append(f"{gene_names[0]} therapeutic patent")

        # Query 3: Gene + antibody patent
        if gene_names:
            queries.append(f"{gene_names[0]} antibody patent")

        # Perform searches
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                # Use Google Patents or regular search
                # Note: In production, you might want to use Google Patents API
                # For now, we'll simulate patent search results

                for query in queries:
                    search_results = await self._web_search(client, query, "patents")
                    results.extend(search_results)

                # Remove duplicates based on link
                seen_links = set()
                unique_results = []
                for result in results:
                    link = result.get('link', '')
                    if link and link not in seen_links:
                        seen_links.add(link)
                        unique_results.append(result)

                return unique_results[:20]  # Limit to 20 results

        except Exception as e:
            print(f"Error in patent search: {e}")
            return []

    async def _search_antibodies(self, gene_symbol: str, gene_names: List[str]) -> List[Dict]:
        """
        Search for antibody binding information

        Args:
            gene_symbol: Primary gene symbol
            gene_names: List of gene name variants

        Returns:
            List of antibody-related results
        """
        results = []

        # Build antibody search queries
        queries = [
            f"{gene_symbol} antibody binding",
            f"{gene_symbol} monoclonal antibody",
            f"anti-{gene_symbol} antibody",
        ]

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                for query in queries:
                    search_results = await self._web_search(client, query, "antibodies")
                    results.extend(search_results)

                # Remove duplicates
                seen_links = set()
                unique_results = []
                for result in results:
                    link = result.get('link', '')
                    if link and link not in seen_links:
                        seen_links.add(link)
                        unique_results.append(result)

                return unique_results[:10]  # Limit to 10 results

        except Exception as e:
            print(f"Error in antibody search: {e}")
            return []

    async def _web_search(
        self,
        client: httpx.AsyncClient,
        query: str,
        search_type: str = "general"
    ) -> List[Dict]:
        """
        Perform web search using a search engine

        Args:
            client: HTTP client
            query: Search query
            search_type: Type of search (patents, antibodies, general)

        Returns:
            List of search results
        """
        try:
            # For patent searches, prioritize patent databases
            if search_type == "patents":
                # Search Google Patents
                patent_results = await self._search_google_patents(client, query)
                if patent_results:
                    return patent_results

            # Fallback to general web search
            # Note: In production, you would use an actual search API
            # For demonstration, we'll return structured placeholder results
            return self._generate_demo_results(query, search_type)

        except Exception as e:
            print(f"Web search error: {e}")
            return []

    async def _search_google_patents(
        self,
        client: httpx.AsyncClient,
        query: str
    ) -> List[Dict]:
        """
        Search Google Patents

        Args:
            client: HTTP client
            query: Search query

        Returns:
            List of patent results
        """
        try:
            # Google Patents search URL
            encoded_query = quote_plus(query)
            url = f"https://patents.google.com/?q={encoded_query}"

            # Note: Actual scraping would require parsing HTML
            # For a production app, use the Google Patents Public Datasets or API
            # For now, we'll return a reference to the search
            return [{
                'title': f"Google Patents Search: {query}",
                'snippet': f"Search results for '{query}' on Google Patents. Click to view full results.",
                'link': url,
                'source': 'Google Patents'
            }]

        except Exception as e:
            print(f"Google Patents search error: {e}")
            return []

    def _generate_demo_results(self, query: str, search_type: str) -> List[Dict]:
        """
        Generate demo search results for testing

        Args:
            query: Search query
            search_type: Type of search

        Returns:
            List of demo results
        """
        if search_type == "patents":
            return [
                {
                    'title': f"Patent Search Results for: {query}",
                    'snippet': (
                        f"To view actual patent results for '{query}', this application would integrate "
                        "with patent databases such as Google Patents, USPTO, or EPO. "
                        "In production, you can use APIs like Google Patents Public Datasets on BigQuery, "
                        "USPTO Patent API, or commercial services like Lens.org or PatentsView."
                    ),
                    'link': f"https://patents.google.com/?q={quote_plus(query)}",
                    'source': 'Demo'
                },
                {
                    'title': f"USPTO Search: {query}",
                    'snippet': (
                        "The United States Patent and Trademark Office (USPTO) maintains a comprehensive "
                        "database of patents. Visit PatFT and AppFT for full-text searching."
                    ),
                    'link': f"https://www.uspto.gov/patents/search",
                    'source': 'Demo'
                },
                {
                    'title': f"European Patent Office: {query}",
                    'snippet': (
                        "The European Patent Office (EPO) Espacenet database provides access to "
                        "millions of patent documents worldwide."
                    ),
                    'link': f"https://worldwide.espacenet.com/patent/search?q={quote_plus(query)}",
                    'source': 'Demo'
                }
            ]
        elif search_type == "antibodies":
            return [
                {
                    'title': f"Antibody Search Results: {query}",
                    'snippet': (
                        f"For actual antibody binding data for '{query}', integrate with databases like "
                        "IEDB (Immune Epitope Database), Antibodypedia, or commercial antibody suppliers."
                    ),
                    'link': f"https://www.iedb.org/",
                    'source': 'Demo'
                },
                {
                    'title': f"PubMed Search: {query}",
                    'snippet': (
                        "Scientific literature search for antibody-related publications. "
                        "PubMed contains millions of biomedical literature citations."
                    ),
                    'link': f"https://pubmed.ncbi.nlm.nih.gov/?term={quote_plus(query)}",
                    'source': 'Demo'
                }
            ]
        else:
            return []
