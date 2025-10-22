"""
Gene Data Manager Module
Handles fetching and caching of Hugo gene data from HGNC API
"""

import httpx
import asyncio
from typing import Dict, List, Optional
import json
from pathlib import Path


class GeneDataManager:
    """
    Manages Hugo gene data from HGNC (Hugo Gene Nomenclature Committee)
    """

    def __init__(self, cache_file: str = "gene_cache.json"):
        self.base_url = "https://rest.genenames.org"
        self.cache_file = Path(cache_file)
        self.gene_cache = {}
        self._load_cache()

    def _load_cache(self):
        """Load gene data from cache file if it exists"""
        if self.cache_file.exists():
            try:
                with open(self.cache_file, 'r') as f:
                    self.gene_cache = json.load(f)
            except Exception:
                self.gene_cache = {}

    def _save_cache(self):
        """Save gene data to cache file"""
        try:
            with open(self.cache_file, 'w') as f:
                json.dump(self.gene_cache, f, indent=2)
        except Exception:
            pass

    async def get_gene_list_async(self, limit: int = 1000) -> List[str]:
        """
        Fetch a list of approved HGNC gene symbols

        Args:
            limit: Maximum number of genes to fetch (default 1000)

        Returns:
            List of gene symbols
        """
        # If we have cached gene list, return it
        if 'gene_list' in self.gene_cache:
            return self.gene_cache['gene_list'][:limit]

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                # Fetch approved gene symbols from HGNC
                headers = {
                    'Accept': 'application/json',
                }

                # Get a sample of common genes - in production, you might want to fetch all
                # or provide a search interface
                response = await client.get(
                    f"{self.base_url}/fetch/status/Approved",
                    headers=headers
                )

                if response.status_code == 200:
                    data = response.json()
                    docs = data.get('response', {}).get('docs', [])
                    genes = sorted([doc['symbol'] for doc in docs if 'symbol' in doc])

                    # Cache the gene list
                    self.gene_cache['gene_list'] = genes
                    self._save_cache()

                    return genes[:limit]
                else:
                    # Fallback to a curated list of common genes
                    return self._get_fallback_gene_list()

        except Exception as e:
            print(f"Error fetching gene list: {e}")
            return self._get_fallback_gene_list()

    def _get_fallback_gene_list(self) -> List[str]:
        """
        Provide a fallback list of common Hugo genes
        """
        return [
            "BRCA1", "BRCA2", "TP53", "EGFR", "KRAS", "ALK", "BRAF", "PIK3CA",
            "PTEN", "RB1", "APC", "MYC", "ERBB2", "HER2", "ESR1", "AR",
            "NRAS", "IDH1", "IDH2", "FLT3", "NPM1", "KIT", "PDGFRA", "MET",
            "RET", "ROS1", "FGFR1", "FGFR2", "FGFR3", "VEGFA", "CD19", "CD20",
            "CD22", "BCMA", "SLAMF7", "PD1", "PDL1", "CTLA4", "LAG3", "TIM3",
            "TIGIT", "CD47", "SIRPA", "BTK", "JAK1", "JAK2", "JAK3", "STAT3",
            "STAT5", "MTOR", "AKT1", "AKT2", "MAPK1", "RAF1", "MEK1", "ERK1",
            "NOTCH1", "NOTCH2", "WNT1", "CTNNB1", "SMAD4", "TGFB1", "IL6",
            "TNF", "IFNG", "IL2", "IL10", "CCR5", "CXCR4", "BCL2", "MCL1",
            "BAX", "CASP3", "CASP8", "CASP9", "APAF1", "XIAP", "SURVIVIN",
            "ATM", "ATR", "CHEK1", "CHEK2", "BRIP1", "PALB2", "RAD51", "MLH1",
            "MSH2", "MSH6", "PMS2", "POLE", "POLD1", "CDK4", "CDK6", "CCND1",
            "CCNE1", "CDH1", "VHL", "TSC1", "TSC2", "NF1", "NF2", "SMARCB1"
        ]

    async def get_gene_info_async(self, gene_symbol: str) -> Dict:
        """
        Fetch detailed information about a specific gene

        Args:
            gene_symbol: HGNC gene symbol

        Returns:
            Dictionary containing gene information
        """
        # Check cache first
        cache_key = f"gene_info_{gene_symbol}"
        if cache_key in self.gene_cache:
            return self.gene_cache[cache_key]

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                headers = {
                    'Accept': 'application/json',
                }

                response = await client.get(
                    f"{self.base_url}/fetch/symbol/{gene_symbol}",
                    headers=headers
                )

                if response.status_code == 200:
                    data = response.json()
                    docs = data.get('response', {}).get('docs', [])

                    if docs:
                        doc = docs[0]
                        gene_info = {
                            'symbol': doc.get('symbol', gene_symbol),
                            'name': doc.get('name', ''),
                            'hgnc_id': doc.get('hgnc_id', ''),
                            'synonyms': doc.get('alias_symbol', []),
                            'prev_symbols': doc.get('prev_symbol', []),
                            'locus_type': doc.get('locus_type', ''),
                            'locus_group': doc.get('locus_group', ''),
                            'location': doc.get('location', ''),
                        }

                        # Cache the result
                        self.gene_cache[cache_key] = gene_info
                        self._save_cache()

                        return gene_info

        except Exception as e:
            print(f"Error fetching gene info for {gene_symbol}: {e}")

        # Return basic info if API fails
        return {
            'symbol': gene_symbol,
            'name': gene_symbol,
            'hgnc_id': '',
            'synonyms': [],
            'prev_symbols': [],
            'locus_type': '',
            'locus_group': '',
            'location': '',
        }

    def get_all_gene_names(self, gene_info: Dict) -> List[str]:
        """
        Get all possible names for a gene (symbol + synonyms + previous symbols)

        Args:
            gene_info: Gene information dictionary

        Returns:
            List of all gene name variants
        """
        names = [gene_info.get('symbol', '')]
        names.extend(gene_info.get('synonyms', []))
        names.extend(gene_info.get('prev_symbols', []))

        # Remove duplicates and empty strings
        return list(filter(None, dict.fromkeys(names)))
