"""PDF generator for market opportunity reports."""
import logging
from datetime import datetime
from typing import List, Dict, Any
from pathlib import Path
from io import BytesIO

from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.colors import HexColor, black, darkblue
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY

logger = logging.getLogger(__name__)


class PDFGenerator:
    """Generates nicely formatted PDF reports for market opportunities."""
    
    def __init__(self, region: str):
        """Initialize PDF generator.
        
        Args:
            region: Region identifier
        """
        self.region = region
        self.output_dir = Path("reports")
        self.output_dir.mkdir(exist_ok=True)
    
    def generate_report(self, opportunities: List[Dict[str, Any]]) -> str:
        """Generate PDF report from opportunities.
        
        Args:
            opportunities: List of opportunity dictionaries
            
        Returns:
            Path to generated PDF file
        """
        if not opportunities:
            logger.warning("No opportunities to generate PDF for")
            return None
        
        # Generate filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"market_opportunities_{self.region}_{timestamp}.pdf"
        filepath = self.output_dir / filename
        
        # Create PDF document
        doc = SimpleDocTemplate(
            str(filepath),
            pagesize=letter,
            rightMargin=0.75*inch,
            leftMargin=0.75*inch,
            topMargin=0.75*inch,
            bottomMargin=0.75*inch
        )
        
        # Build story (content)
        story = []
        styles = self._get_styles()
        
        # Title page
        story.extend(self._create_title_page(styles))
        story.append(PageBreak())
        
        # Executive summary
        story.extend(self._create_executive_summary(opportunities, styles))
        story.append(Spacer(1, 0.3*inch))
        
        # Opportunities section
        story.extend(self._create_opportunities_section(opportunities, styles))
        
        # Build PDF
        doc.build(story)
        
        logger.info(f"PDF report generated: {filepath}")
        return str(filepath)
    
    def _get_styles(self) -> Dict:
        """Get paragraph styles for PDF.
        
        Returns:
            Dictionary of styles
        """
        styles = getSampleStyleSheet()
        
        # Custom styles
        custom_styles = {
            'title': ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=24,
                textColor=HexColor('#1a237e'),
                spaceAfter=30,
                alignment=TA_CENTER,
                fontName='Helvetica-Bold'
            ),
            'subtitle': ParagraphStyle(
                'CustomSubtitle',
                parent=styles['Heading2'],
                fontSize=14,
                textColor=HexColor('#424242'),
                spaceAfter=12,
                alignment=TA_CENTER,
                fontName='Helvetica'
            ),
            'heading': ParagraphStyle(
                'CustomHeading',
                parent=styles['Heading2'],
                fontSize=16,
                textColor=HexColor('#1a237e'),
                spaceAfter=12,
                spaceBefore=12,
                fontName='Helvetica-Bold'
            ),
            'subheading': ParagraphStyle(
                'CustomSubheading',
                parent=styles['Heading3'],
                fontSize=14,
                textColor=HexColor('#424242'),
                spaceAfter=8,
                spaceBefore=8,
                fontName='Helvetica-Bold'
            ),
            'body': ParagraphStyle(
                'CustomBody',
                parent=styles['BodyText'],
                fontSize=11,
                textColor=black,
                spaceAfter=12,
                alignment=TA_JUSTIFY,
                leading=14
            ),
            'score': ParagraphStyle(
                'ScoreStyle',
                parent=styles['BodyText'],
                fontSize=12,
                textColor=HexColor('#2e7d32'),
                spaceAfter=8,
                fontName='Helvetica-Bold'
            ),
            'metadata': ParagraphStyle(
                'MetadataStyle',
                parent=styles['BodyText'],
                fontSize=9,
                textColor=HexColor('#757575'),
                spaceAfter=4,
                fontName='Helvetica-Oblique'
            )
        }
        
        return {**styles, **custom_styles}
    
    def _create_title_page(self, styles: Dict) -> List:
        """Create title page.
        
        Args:
            styles: Dictionary of styles
            
        Returns:
            List of story elements
        """
        story = []
        
        # Title
        title_text = f"Market Opportunities Report"
        story.append(Spacer(1, 2*inch))
        story.append(Paragraph(title_text, styles['title']))
        story.append(Spacer(1, 0.3*inch))
        
        # Region
        region_text = f"Region: {self.region.upper()}"
        story.append(Paragraph(region_text, styles['subtitle']))
        story.append(Spacer(1, 0.5*inch))
        
        # Date
        date_text = f"Generated: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}"
        story.append(Paragraph(date_text, styles['subtitle']))
        story.append(Spacer(1, 1*inch))
        
        # Description
        desc_text = (
            "This report contains market opportunities and business ideas "
            "identified through analysis of Reddit discussions, Google Trends, "
            "and news articles. Each opportunity is scored based on potential "
            "market demand and feasibility."
        )
        story.append(Paragraph(desc_text, styles['body']))
        
        return story
    
    def _create_executive_summary(self, opportunities: List[Dict[str, Any]], styles: Dict) -> List:
        """Create executive summary section.
        
        Args:
            opportunities: List of opportunities
            styles: Dictionary of styles
            
        Returns:
            List of story elements
        """
        story = []
        
        story.append(Paragraph("Executive Summary", styles['heading']))
        story.append(Spacer(1, 0.2*inch))
        
        # Summary statistics
        total_opps = len(opportunities)
        avg_score = sum(opp.get('opportunity_score', 0.0) for opp in opportunities) / total_opps if total_opps > 0 else 0
        high_score_count = sum(1 for opp in opportunities if opp.get('opportunity_score', 0.0) >= 0.8)
        
        summary_data = [
            ['Metric', 'Value'],
            ['Total Opportunities', str(total_opps)],
            ['Average Opportunity Score', f"{avg_score:.1%}"],
            ['High-Score Opportunities (≥80%)', str(high_score_count)],
        ]
        
        summary_table = Table(summary_data, colWidths=[3*inch, 2*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), HexColor('#1a237e')),
            ('TEXTCOLOR', (0, 0), (-1, 0), HexColor('#ffffff')),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), HexColor('#f5f5f5')),
            ('GRID', (0, 0), (-1, -1), 1, HexColor('#cccccc')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [HexColor('#ffffff'), HexColor('#f5f5f5')]),
        ]))
        
        story.append(summary_table)
        
        return story
    
    def _create_opportunities_section(self, opportunities: List[Dict[str, Any]], styles: Dict) -> List:
        """Create opportunities section.
        
        Args:
            opportunities: List of opportunities
            styles: Dictionary of styles
            
        Returns:
            List of story elements
        """
        story = []
        
        story.append(Paragraph("Market Opportunities", styles['heading']))
        story.append(Spacer(1, 0.2*inch))
        
        for idx, opp in enumerate(opportunities, 1):
            # Opportunity header
            title = opp.get('title', 'Untitled Opportunity')
            story.append(Paragraph(f"{idx}. {title}", styles['subheading']))
            story.append(Spacer(1, 0.1*inch))
            
            # Score
            score = opp.get('opportunity_score', 0.0)
            score_percent = f"{score:.1%}"
            story.append(Paragraph(f"Opportunity Score: {score_percent}", styles['score']))
            story.append(Spacer(1, 0.1*inch))
            
            # Description
            description = opp.get('description', 'No description available.')
            # Clean description for PDF
            description = description.replace('\n', ' ').strip()
            if len(description) > 500:
                description = description[:497] + "..."
            story.append(Paragraph(description, styles['body']))
            story.append(Spacer(1, 0.15*inch))
            
            # Insights
            insights = opp.get('insights', '')
            if insights:
                story.append(Paragraph("<b>Key Insights:</b>", styles['subheading']))
                insights_clean = insights.replace('\n', ' ').strip()
                if len(insights_clean) > 400:
                    insights_clean = insights_clean[:397] + "..."
                story.append(Paragraph(insights_clean, styles['body']))
                story.append(Spacer(1, 0.15*inch))
            
            # Keywords/Tags
            keywords = opp.get('keywords', '')
            if keywords:
                story.append(Paragraph(f"<b>Tags:</b> {keywords}", styles['metadata']))
                story.append(Spacer(1, 0.1*inch))
            
            # Source URL if available
            url = opp.get('url', '')
            if url:
                story.append(Paragraph(f"<b>Source:</b> <link href='{url}' color='blue'>{url[:60]}...</link>", styles['metadata']))
            
            # Add spacing between opportunities
            if idx < len(opportunities):
                story.append(Spacer(1, 0.3*inch))
                story.append(Paragraph("─" * 80, styles['metadata']))
                story.append(Spacer(1, 0.3*inch))
        
        return story
    
    def generate_pdf_bytes(self, opportunities: List[Dict[str, Any]]) -> BytesIO:
        """Generate PDF as bytes in memory.
        
        Args:
            opportunities: List of opportunity dictionaries
            
        Returns:
            BytesIO object containing PDF
        """
        buffer = BytesIO()
        
        # Create PDF document in memory
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=0.75*inch,
            leftMargin=0.75*inch,
            topMargin=0.75*inch,
            bottomMargin=0.75*inch
        )
        
        # Build story
        story = []
        styles = self._get_styles()
        
        # Title page
        story.extend(self._create_title_page(styles))
        story.append(PageBreak())
        
        # Executive summary
        story.extend(self._create_executive_summary(opportunities, styles))
        story.append(Spacer(1, 0.3*inch))
        
        # Opportunities section
        story.extend(self._create_opportunities_section(opportunities, styles))
        
        # Build PDF
        doc.build(story)
        
        buffer.seek(0)
        return buffer

