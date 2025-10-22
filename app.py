"""
Hugo Gene Patent Search Application
A Shiny for Python web app for searching patents related to Hugo genes
"""

from shiny import App, ui, render, reactive
import asyncio
from modules.gene_data import GeneDataManager
from modules.patent_search import PatentSearcher

# Initialize managers
gene_manager = GeneDataManager()
patent_searcher = PatentSearcher()

# UI Definition
app_ui = ui.page_fluid(
    ui.panel_title("Hugo Gene Patent Search"),

    ui.layout_sidebar(
        ui.sidebar(
            ui.input_select(
                id="gene_select",
                label="Select a Hugo Gene:",
                choices={},
                selected=None,
                width="100%"
            ),
            ui.input_action_button(
                id="search_btn",
                label="Search Patents",
                class_="btn-primary mt-3",
                width="100%"
            ),
            ui.output_ui("gene_info"),
            width=350
        ),

        ui.navset_tab(
            ui.nav_panel(
                "Search Results",
                ui.output_ui("search_status"),
                ui.output_ui("patent_results")
            ),
            ui.nav_panel(
                "Gene Details",
                ui.output_ui("gene_details")
            ),
            ui.nav_panel(
                "About",
                ui.markdown("""
                ### About This App

                This application searches for patents related to Hugo Gene Nomenclature Committee (HGNC) genes.

                **Features:**
                - Select from official HGNC gene symbols
                - Automatic synonym lookup
                - Patent search including gene synonyms
                - Antibody binding information

                **How to use:**
                1. Select a gene from the dropdown
                2. Click "Search Patents"
                3. View results in the Search Results tab

                **Data Sources:**
                - Gene data: HGNC (Hugo Gene Nomenclature Committee)
                - Patent search: Web search APIs
                """)
            )
        )
    )
)


# Server Logic
def server(input, output, session):
    # Reactive value to store gene data
    gene_data = reactive.Value({})
    search_results = reactive.Value(None)
    is_loading = reactive.Value(False)

    @reactive.Effect
    async def load_gene_list():
        """Load gene list on startup"""
        try:
            genes = await gene_manager.get_gene_list_async()
            gene_choices = {gene: gene for gene in genes}

            ui.update_select(
                id="gene_select",
                choices=gene_choices,
                selected=genes[0] if genes else None
            )
        except Exception as e:
            ui.notification_show(
                f"Error loading gene list: {str(e)}",
                type="error",
                duration=5
            )

    @output
    @render.ui
    def gene_info():
        """Display basic gene information"""
        if not input.gene_select():
            return ui.div()

        gene = input.gene_select()
        data = gene_data.get()

        if not data:
            return ui.div(
                ui.p(f"Selected gene: {gene}"),
                class_="mt-3 text-muted"
            )

        synonyms = data.get('synonyms', [])
        synonym_text = ", ".join(synonyms) if synonyms else "None"

        return ui.div(
            ui.hr(),
            ui.h6("Gene Information", class_="mt-3"),
            ui.p(ui.strong("Symbol: "), gene),
            ui.p(ui.strong("Synonyms: "), synonym_text),
            class_="mt-3"
        )

    @output
    @render.ui
    def gene_details():
        """Display detailed gene information"""
        if not input.gene_select():
            return ui.div(
                ui.p("Please select a gene to view details."),
                class_="text-muted p-3"
            )

        gene = input.gene_select()
        data = gene_data.get()

        if not data:
            return ui.div(
                ui.p("Loading gene information..."),
                class_="text-muted p-3"
            )

        details_html = f"""
        <div class="card">
            <div class="card-body">
                <h5 class="card-title">{data.get('symbol', gene)}</h5>
                <p class="card-text"><strong>Name:</strong> {data.get('name', 'N/A')}</p>
                <p class="card-text"><strong>HGNC ID:</strong> {data.get('hgnc_id', 'N/A')}</p>
                <p class="card-text"><strong>Synonyms:</strong> {', '.join(data.get('synonyms', [])) or 'None'}</p>
                <p class="card-text"><strong>Previous Symbols:</strong> {', '.join(data.get('prev_symbols', [])) or 'None'}</p>
                <p class="card-text"><strong>Locus Type:</strong> {data.get('locus_type', 'N/A')}</p>
            </div>
        </div>
        """
        return ui.HTML(details_html)

    @reactive.Effect
    @reactive.event(input.gene_select)
    async def update_gene_data():
        """Fetch gene data when selection changes"""
        if not input.gene_select():
            return

        try:
            gene = input.gene_select()
            data = await gene_manager.get_gene_info_async(gene)
            gene_data.set(data)
        except Exception as e:
            ui.notification_show(
                f"Error fetching gene data: {str(e)}",
                type="warning",
                duration=3
            )

    @reactive.Effect
    @reactive.event(input.search_btn)
    async def perform_search():
        """Perform patent search when button is clicked"""
        if not input.gene_select():
            ui.notification_show(
                "Please select a gene first.",
                type="warning",
                duration=3
            )
            return

        is_loading.set(True)
        gene = input.gene_select()

        try:
            # Get gene data with synonyms
            data = gene_data.get()
            if not data:
                data = await gene_manager.get_gene_info_async(gene)
                gene_data.set(data)

            # Perform search
            ui.notification_show(
                f"Searching for patents related to {gene}...",
                type="message",
                duration=3
            )

            results = await patent_searcher.search_gene_patents_async(
                gene_symbol=data.get('symbol', gene),
                synonyms=data.get('synonyms', []),
                prev_symbols=data.get('prev_symbols', [])
            )

            search_results.set(results)

            ui.notification_show(
                f"Search completed! Found {len(results.get('patents', []))} results.",
                type="message",
                duration=5
            )

        except Exception as e:
            ui.notification_show(
                f"Search error: {str(e)}",
                type="error",
                duration=5
            )
            search_results.set(None)
        finally:
            is_loading.set(False)

    @output
    @render.ui
    def search_status():
        """Display search status"""
        if is_loading.get():
            return ui.div(
                ui.div(
                    class_="spinner-border text-primary",
                    role="status"
                ),
                ui.p("Searching for patents...", class_="ms-2 d-inline-block"),
                class_="p-3"
            )
        return ui.div()

    @output
    @render.ui
    def patent_results():
        """Display patent search results"""
        results = search_results.get()

        if results is None:
            return ui.div(
                ui.p("Click 'Search Patents' to begin searching."),
                class_="text-muted p-3"
            )

        patents = results.get('patents', [])
        antibodies = results.get('antibodies', [])
        search_terms = results.get('search_terms', [])

        if not patents and not antibodies:
            return ui.div(
                ui.p("No results found."),
                class_="text-muted p-3"
            )

        # Build results HTML
        html_parts = []

        # Search terms used
        html_parts.append(f"""
        <div class="alert alert-info">
            <strong>Search terms used:</strong> {', '.join(search_terms)}
        </div>
        """)

        # Patent results
        if patents:
            html_parts.append("<h5 class='mt-4'>Patent Results</h5>")
            for i, patent in enumerate(patents[:20], 1):  # Limit to 20 results
                html_parts.append(f"""
                <div class="card mb-3">
                    <div class="card-body">
                        <h6 class="card-subtitle mb-2 text-muted">Result {i}</h6>
                        <h5 class="card-title">{patent.get('title', 'No title')}</h5>
                        <p class="card-text">{patent.get('snippet', 'No description available')}</p>
                        <a href="{patent.get('link', '#')}" target="_blank" class="btn btn-sm btn-outline-primary">View Patent</a>
                    </div>
                </div>
                """)

        # Antibody results
        if antibodies:
            html_parts.append("<h5 class='mt-4'>Antibody Binding Information</h5>")
            for i, antibody in enumerate(antibodies[:10], 1):  # Limit to 10 results
                html_parts.append(f"""
                <div class="card mb-3">
                    <div class="card-body">
                        <h6 class="card-subtitle mb-2 text-muted">Antibody Result {i}</h6>
                        <h5 class="card-title">{antibody.get('title', 'No title')}</h5>
                        <p class="card-text">{antibody.get('snippet', 'No description available')}</p>
                        <a href="{antibody.get('link', '#')}" target="_blank" class="btn btn-sm btn-outline-primary">View Details</a>
                    </div>
                </div>
                """)

        return ui.HTML(''.join(html_parts))


# Create the app
app = App(app_ui, server)
