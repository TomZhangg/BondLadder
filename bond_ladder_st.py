import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import numpy as np
from io import BytesIO
import base64
import os

st.set_page_config(page_title="Bond Ladder Analytics", layout="wide")

#### Function to generate a PDF report

def generate_pdf_report(df, total_invested, total_annual_income, weighted_avg_yield, avg_maturity, duration, logo_path=None):
    """Generate PDF report using matplotlib and reportlab"""


#import report libraries on generation
    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import letter
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak, Image, KeepTogether
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import inch
        from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY
        from reportlab.pdfgen import canvas
        import matplotlib.pyplot as plt
        import matplotlib

        matplotlib.use('Agg')
        
        # Make a copy of the dataframe to avoid modifying the original
        df = df.copy()
        
        # Calculate income projections upfront
        df['total_income_to_maturity'] = df['annual_income'] * df['years_to_maturity']
        df['total_return'] = df['amount'] + df['total_income_to_maturity']
        
        buffer = BytesIO()
        
        # Custom page template with header and footer
        class HeaderFooterCanvas(canvas.Canvas):
            def __init__(self, *args, **kwargs):
                canvas.Canvas.__init__(self, *args, **kwargs)
                self.pages = []
                self.logo_path = logo_path
                
            def showPage(self):
                self.pages.append(dict(self.__dict__))
                self._startPage()
                
            def save(self):
                page_count = len(self.pages)
                for page_num, page in enumerate(self.pages, start=1):
                    self.__dict__.update(page)
                    if page_num > 1:  # Skip header/footer on title page
                        self.draw_header_footer(page_num, page_count)
                    canvas.Canvas.showPage(self)
                canvas.Canvas.save(self)
                
            def draw_header_footer(self, page_num, page_count):
                self.saveState()
                # Header with logo
                
                # Footer
                self.setFont('Helvetica', 9)
                self.setFillColor(colors.HexColor('#7f8c8d'))
                footer_text = f"Bond Ladder Investment Proposal | {datetime.now().strftime('%B %d, %Y')}"
                self.drawString(0.75*inch, 0.5*inch, footer_text)
                self.drawRightString(7.75*inch, 0.5*inch, f"Page {page_num - 1} of {page_count - 1}")
                self.restoreState()
        
        doc = SimpleDocTemplate(
            buffer, 
            pagesize=letter, 
            rightMargin=0.75*inch, 
            leftMargin=0.75*inch, 
            topMargin=0.75*inch, 
            bottomMargin=0.75*inch
        )
        
        elements = []
        styles = getSampleStyleSheet()
        
        # Define custom styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontName='Helvetica-Bold',
            fontSize=28,
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=12,
            alignment=TA_LEFT,
            leading=34
        )
        
        subtitle_style = ParagraphStyle(
            'Subtitle',
            parent=styles['Normal'],
            fontName='Helvetica',
            fontSize=16,
            textColor=colors.HexColor('#34495e'),
            spaceAfter=30,
            alignment=TA_LEFT
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontName='Helvetica-Bold',
            fontSize=16,
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=10,
            spaceBefore=5,
            leading=20
        )
        
        body_style = ParagraphStyle(
            'BodyText',
            parent=styles['Normal'],
            fontName='Helvetica',
            fontSize=11,
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=12,
            leading=14,
            alignment=TA_JUSTIFY
        )



        # ====================
        # TITLE PAGE
        # ====================
        # Add logo to title page if provided
        if logo_path and os.path.exists(logo_path):
            try:
                logo = Image(logo_path, width=1.75*inch, height=0.75*inch)
                elements.append(logo)
            except:
                pass  # If logo fails to load, continue without it
        
        elements.append(Spacer(1, 1.5*inch))
        
        title = Paragraph("Bond Ladder Investment Proposal", title_style)
        elements.append(title)
        
        subtitle = Paragraph("Portfolio Analysis & Strategy", subtitle_style)
        elements.append(subtitle)
        
        elements.append(Spacer(0.3, 1*inch))
        
        # Summary box on title page
        maturity_min_years = float(df['years_to_maturity'].min()) if 'years_to_maturity' in df.columns and len(df) > 0 else 0.0
        maturity_max_years = float(df['years_to_maturity'].max()) if 'years_to_maturity' in df.columns and len(df) > 0 else 0.0
        summary_box_data = [
            ['Portfolio Snapshot', ''],
            ['Total Investment', f'${total_invested:,.2f}'],
            ['Weighted Average Yield', f'{weighted_avg_yield:.2f}%'],
            ['Average Maturity', f'{avg_maturity:.1f} years'],
            ['Maturity Range', f'{maturity_min_years:.1f} - {maturity_max_years:.1f} years'],
            ['Projected Annual Income', f'${total_annual_income:,.2f}'],
        ]
        
        summary_box = Table(summary_box_data, colWidths=[3*inch, 2*inch])
        summary_box.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c3e50')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 13),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('TOPPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#ecf0f1')),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 11),
            ('LEFTPADDING', (0, 0), (-1, -1), 12),
            ('RIGHTPADDING', (0, 0), (-1, -1), 12),
            ('TOPPADDING', (0, 1), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 10),
            ('LINEBELOW', (0, 0), (-1, -2), 0.5, colors.HexColor('#bdc3c7')),
        ]))
        
        elements.append(summary_box)
        elements.append(Spacer(1, 0.5*inch))
        
        date_text = Paragraph(
            f"<font size=10 color='#7f8c8d'>Report Generated: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}</font>", 
            body_style
        )
        elements.append(date_text)
        
        # ====================
        # PAGE 2: EXECUTIVE SUMMARY
        # ====================
        elements.append(PageBreak())
        
        elements.append(Paragraph("Executive Summary", heading_style))
        elements.append(Spacer(1, 0.15*inch))
        
        # Calculate key metrics for executive summary
        total_income = df['total_income_to_maturity'].sum()
        total_return = df['total_return'].sum()
        
        exec_summary_text = f"""
        This bond ladder investment proposal outlines a structured fixed-income strategy designed to provide 
        predictable income streams while managing interest rate risk through maturity diversification. 
        The portfolio consists of {len(df)} bonds with a total investment of ${total_invested:,.2f}, 
        generating an estimated ${total_annual_income:,.2f} in annual income at a weighted average yield of {weighted_avg_yield:.2f}%.
        <br/><br/>
        Over the investment horizon, this ladder is projected to produce ${total_income:,.2f} in total income, 
        resulting in a cumulative return of ${total_return:,.2f}. The portfolio maintains an average duration 
        of {duration:.2f} years, providing a balanced approach to interest rate sensitivity.
        """
        
        elements.append(Paragraph(exec_summary_text, body_style))
        elements.append(Spacer(1, 0.25*inch))
        
        # Key metrics table
        elements.append(Paragraph("Portfolio Metrics", heading_style))
        elements.append(Spacer(1, 0.1*inch))
        
        metrics_data = [
            ['Metric', 'Value'],
            ['Total Investment', f'${total_invested:,.2f}'],
            ['Number of Holdings', f'{len(df)}'],
            ['Weighted Average Yield', f'{weighted_avg_yield:.2f}%'],
            ['Annual Income', f'${total_annual_income:,.2f}'],
            ['Portfolio Duration', f'{duration:.2f} years'],
            ['Average Maturity', f'{avg_maturity:.2f} years'],
            ['Total Projected Income', f'${total_income:,.2f}'],
            ['Total Return', f'${total_return:,.2f}'],
        ]
        
        metrics_table = Table(metrics_data, colWidths=[3.5*inch, 2.5*inch])
        metrics_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495e')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (0, -1), 'LEFT'),
            ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('TOPPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.white),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('LEFTPADDING', (0, 0), (-1, -1), 12),
            ('RIGHTPADDING', (0, 0), (-1, -1), 12),
            ('TOPPADDING', (0, 1), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 10),
            ('LINEBELOW', (0, 0), (-1, -2), 0.5, colors.HexColor('#bdc3c7')),
            ('LINEBELOW', (0, -1), (-1, -1), 1.5, colors.HexColor('#2c3e50')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')])
        ]))
        
        elements.append(metrics_table)
        
        # ====================
        # PAGE 3: MATURITY LADDER ANALYSIS
        # ====================
        elements.append(PageBreak())
        
        elements.append(Paragraph("Maturity Ladder Structure", heading_style))
        elements.append(Spacer(1, 0.15*inch))
        
        ladder_text = """
        The bond ladder structure provides systematic maturity dates that allow for regular reinvestment opportunities 
        and liquidity events. This approach helps mitigate reinvestment risk and provides flexibility to respond to 
        changing market conditions.
        """
        elements.append(Paragraph(ladder_text, body_style))
        elements.append(Spacer(1, 0.2*inch))
        
        # Create maturity timeline chart
        fig, ax = plt.subplots(figsize=(7, 4))
        fig.patch.set_facecolor('white')
        
        scatter = ax.scatter(df['maturity'], df['amount'], c=df['yield'], 
                           cmap='RdYlGn', s=250, alpha=0.8, edgecolors='white', linewidth=2, zorder=3)
        ax.plot(df['maturity'], df['amount'], color='#3498db', alpha=0.3, linewidth=2, linestyle='--', zorder=2)
        
        ax.set_xlabel('Maturity Date', fontsize=11, fontweight='bold')
        ax.set_ylabel('Investment Amount ($)', fontsize=11, fontweight='bold')
        ax.set_title('Bond Maturity Timeline', fontsize=13, fontweight='bold', pad=15)
        ax.tick_params(axis='x', rotation=30)
        ax.grid(True, alpha=0.3, linestyle='-', linewidth=0.5)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        
        cbar = plt.colorbar(scatter, ax=ax)
        cbar.set_label('Yield (%)', fontsize=10)
        
        plt.tight_layout()
        
        img_buffer = BytesIO()
        plt.savefig(img_buffer, format='png', dpi=200, bbox_inches='tight', facecolor='white')
        img_buffer.seek(0)
        plt.close()
        
        img = Image(img_buffer, width=6.5*inch, height=3.5*inch)
        elements.append(img)
        elements.append(Spacer(1, 0.2*inch))
        
        # Maturity gap analysis
        if len(df) > 1:
            df_sorted = df.sort_values('maturity')
            gaps = df_sorted['maturity'].diff().dt.days / 365.25
            avg_gap = gaps.mean()
            max_gap = gaps.max()
            min_gap = gaps[gaps > 0].min() if any(gaps > 0) else 0
            
            gap_text = f"""
            <b>Maturity Gap Analysis:</b> The ladder maintains an average spacing of {avg_gap:.1f} years between maturities, 
            with gaps ranging from {min_gap:.1f} to {max_gap:.1f} years. This distribution provides regular liquidity events 
            while maintaining portfolio stability.
            """
            elements.append(Paragraph(gap_text, body_style))
        
        # ====================
        # PAGE 4: YIELD ANALYSIS
        # ====================
        elements.append(PageBreak())
        
        elements.append(Paragraph("Yield Analysis", heading_style))
        elements.append(Spacer(1, 0.15*inch))
        
        yield_text = f"""
        The portfolio achieves a weighted average yield of {weighted_avg_yield:.2f}%, representing the blended return 
        across all holdings. Individual bond yields range from {df['yield'].min():.2f}% to {df['yield'].max():.2f}%, 
        reflecting varying credit quality, maturity profiles, and market conditions.
        """
        elements.append(Paragraph(yield_text, body_style))
        elements.append(Spacer(1, 0.2*inch))
        
        # Create yield chart
        fig, ax = plt.subplots(figsize=(7, 4))
        fig.patch.set_facecolor('white')
        
        colors_list = plt.cm.RdYlGn(np.linspace(0.3, 0.9, len(df)))
        bars = ax.bar(df['name'], df['yield'], color=colors_list, alpha=0.85, edgecolor='white', linewidth=1.5)
        
        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{height:.2f}%', ha='center', va='bottom', fontsize=9)
        
        ax.axhline(y=weighted_avg_yield, color='red', linestyle='--', linewidth=2, alpha=0.7, 
                  label=f'Weighted Avg: {weighted_avg_yield:.2f}%')
        
        ax.set_xlabel('Bond', fontsize=11, fontweight='bold')
        ax.set_ylabel('Yield (%)', fontsize=11, fontweight='bold')
        ax.set_title('Yield by Bond Position', fontsize=13, fontweight='bold', pad=15)
        ax.tick_params(axis='x', rotation=45)
        ax.legend()
        ax.grid(True, alpha=0.3, axis='y', linestyle='-', linewidth=0.5)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        
        plt.tight_layout()
        
        img_buffer = BytesIO()
        plt.savefig(img_buffer, format='png', dpi=200, bbox_inches='tight', facecolor='white')
        img_buffer.seek(0)
        plt.close()
        
        img = Image(img_buffer, width=6.5*inch, height=3.5*inch)
        elements.append(img)
        elements.append(Spacer(1, 0.2*inch))
        
        yield_analysis = f"""
        <b>Yield Strategy:</b> The ladder employs a diversified yield approach, with {weighted_avg_yield:.2f}% 
        representing the portfolio's income-generating capacity. Higher-yielding positions in later maturities 
        help offset reinvestment risk, while near-term holdings provide liquidity and stability.
        """
        elements.append(Paragraph(yield_analysis, body_style))
        
        # ====================
        # PAGE 5: INCOME DISTRIBUTION
        # ====================
        elements.append(PageBreak())
        
        elements.append(Paragraph("Income Distribution & Cash Flow", heading_style))
        elements.append(Spacer(1, 0.15*inch))
        
        income_text = f"""
        The portfolio generates ${total_annual_income:,.2f} in annual income, distributed across {len(df)} positions. 
        This diversified income stream provides stable cash flow while managing concentration risk.
        """
        elements.append(Paragraph(income_text, body_style))
        elements.append(Spacer(1, 0.2*inch))
        
        # Create income distribution charts
        fig = plt.figure(figsize=(7, 6))
        fig.patch.set_facecolor('white')
        
        # Annual income by bond
        ax1 = plt.subplot(2, 1, 1)
        bars = ax1.bar(df['name'], df['annual_income'], color='#3498db', alpha=0.85, edgecolor='white', linewidth=1.5)
        
        for bar in bars:
            height = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width()/2., height,
                   f'${height:,.0f}', ha='center', va='bottom', fontsize=8)
        
        ax1.set_xlabel('Bond', fontsize=10, fontweight='bold')
        ax1.set_ylabel('Annual Income ($)', fontsize=10, fontweight='bold')
        ax1.set_title('Annual Income by Position', fontsize=12, fontweight='bold', pad=12)
        ax1.tick_params(axis='x', rotation=45)
        ax1.grid(True, alpha=0.3, axis='y', linestyle='-', linewidth=0.5)
        ax1.spines['top'].set_visible(False)
        ax1.spines['right'].set_visible(False)
        
        # Income distribution pie chart
        ax2 = plt.subplot(2, 1, 2)
        colors_pie = plt.cm.Set3(np.linspace(0, 1, len(df)))
        wedges, texts, autotexts = ax2.pie(df['annual_income'], labels=df['name'], autopct='%1.1f%%',
                                           colors=colors_pie, startangle=90, 
                                           wedgeprops=dict(edgecolor='white', linewidth=2))
        for text in texts:
            text.set_fontsize(9)
        for autotext in autotexts:
            autotext.set_color('white')
            autotext.set_fontsize(8)
            autotext.set_fontweight('bold')
        ax2.set_title('Income Distribution by Position', fontsize=12, fontweight='bold', pad=12)
        
        plt.tight_layout()
        
        img_buffer = BytesIO()
        plt.savefig(img_buffer, format='png', dpi=200, bbox_inches='tight', facecolor='white')
        img_buffer.seek(0)
        plt.close()
        
        img = Image(img_buffer, width=6.5*inch, height=5*inch)
        elements.append(img)
        
        # ====================
        # PAGE 6: MATURITY DISTRIBUTION
        # ====================
        elements.append(PageBreak())
        
        elements.append(Paragraph("Maturity Distribution", heading_style))
        elements.append(Spacer(1, 0.15*inch))
        
        mat_text = """
        The distribution of investments across maturity years demonstrates the ladder's structural balance, 
        ensuring regular maturity events for reinvestment while maintaining portfolio continuity.
        """
        elements.append(Paragraph(mat_text, body_style))
        elements.append(Spacer(1, 0.2*inch))
        
        # Create maturity distribution chart
        fig, ax = plt.subplots(figsize=(7, 4))
        fig.patch.set_facecolor('white')
        
        df['maturity_year'] = df['maturity'].dt.year
        maturity_by_year = df.groupby('maturity_year')['amount'].sum()
        
        bars = ax.bar(maturity_by_year.index, maturity_by_year.values, 
                     color='#3498db', alpha=0.85, edgecolor='white', linewidth=1.5)
        
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'${height:,.0f}', ha='center', va='bottom', fontsize=9)
        
        ax.set_xlabel('Maturity Year', fontsize=11, fontweight='bold')
        ax.set_ylabel('Total Investment ($)', fontsize=11, fontweight='bold')
        ax.set_title('Investment Amount by Maturity Year', fontsize=13, fontweight='bold', pad=15)
        ax.grid(True, alpha=0.3, axis='y', linestyle='-', linewidth=0.5)
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        
        plt.tight_layout()
        
        img_buffer = BytesIO()
        plt.savefig(img_buffer, format='png', dpi=200, bbox_inches='tight', facecolor='white')
        img_buffer.seek(0)
        plt.close()
        
        img = Image(img_buffer, width=6.5*inch, height=3.5*inch)
        elements.append(img)
        elements.append(Spacer(1, 0.2*inch))
        
        # Year distribution analysis
        year_counts = df['maturity_year'].value_counts().sort_index()
        dist_text = f"""
        <b>Distribution Analysis:</b> Maturities span {year_counts.index.min()} to {year_counts.index.max()}, 
        with an average of ${(df['amount'].sum() / len(year_counts)):,.0f} allocated per year. 
        This balanced distribution ensures consistent cash flow availability throughout the investment horizon.
        """
        elements.append(Paragraph(dist_text, body_style))
        
        # ====================
        # PAGE 7: PORTFOLIO HOLDINGS
        # ====================
        elements.append(PageBreak())
        
        elements.append(Paragraph("Portfolio Holdings Detail", heading_style))
        elements.append(Spacer(1, 0.15*inch))
        
        holdings_text = """
        The following table provides comprehensive details on each bond position within the ladder, including 
        security identification, investment amount, yield, maturity date, and projected income.
        """
        elements.append(Paragraph(holdings_text, body_style))
        elements.append(Spacer(1, 0.2*inch))
        
        # Bond holdings table
        bond_data = [['#', 'Security Name', 'Type', 'Amount', 'Yield', 'Maturity', 'Years', 'Annual Income']]
        for idx, row in df.iterrows():
            sec_name = row['security_name'] if row['security_name'] != '-' else 'Not Specified'
            sec_type = row['security_type'] if row['security_type'] != '-' else '-'
            bond_data.append([
                row['name'].replace('Bond ', ''),
                sec_name,
                sec_type,
                f"${row['amount']:,.0f}",
                f"{row['yield']:.2f}%",
                row['maturity'].strftime('%m/%d/%Y'),
                f"{row['years_to_maturity']:.1f}",
                f"${row['annual_income']:,.0f}"
            ])
        
        bond_table = Table(bond_data, colWidths=[0.4*inch, 1.6*inch, 0.8*inch, 0.9*inch, 0.6*inch, 0.9*inch, 0.5*inch, 0.9*inch])
        bond_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495e')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (2, -1), 'LEFT'),
            ('ALIGN', (3, 0), (-1, -1), 'RIGHT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 9),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
            ('TOPPADDING', (0, 0), (-1, 0), 10),
            ('BACKGROUND', (0, 1), (-1, -1), colors.white),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('LEFTPADDING', (0, 0), (-1, -1), 6),
            ('RIGHTPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 1), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 8),
            ('LINEBELOW', (0, 0), (-1, -2), 0.5, colors.HexColor('#bdc3c7')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')])
        ]))
        
        elements.append(bond_table)
        
        # ====================
        # PAGE 8: INCOME PROJECTION
        # ====================
        elements.append(PageBreak())
        
        elements.append(Paragraph("Income Projection & Total Return", heading_style))
        elements.append(Spacer(1, 0.15*inch))
        
        projection_text = f"""
        Based on current yields and maturity schedules, the portfolio is projected to generate 
        ${total_income:,.2f} in total income over the investment horizon. Combined with principal return, 
        this results in a total portfolio value of ${total_return:,.2f}.
        """
        elements.append(Paragraph(projection_text, body_style))
        elements.append(Spacer(1, 0.2*inch))
        projection_data = [['#', 'Security', 'Invested', 'Annual Income', 'Total Income', 'Total Return']]
        for idx, row in df.iterrows():
            sec_name = row['security_name'] if row['security_name'] != '-' else 'Not Specified'
            projection_data.append([
                row['name'].replace('Bond ', ''),
                sec_name,
                f"${row['amount']:,.0f}",
                f"${row['annual_income']:,.0f}",
                f"${row['total_income_to_maturity']:,.0f}",
                f"${row['total_return']:,.0f}"
            ])
        
        projection_data.append([
            'TOTAL',
            '',
            f"${df['amount'].sum():,.0f}",
            f"${df['annual_income'].sum():,.0f}",
            f"${df['total_income_to_maturity'].sum():,.0f}",
            f"${df['total_return'].sum():,.0f}"
        ])
        
        projection_table = Table(projection_data, colWidths=[0.4*inch, 2*inch, 1.2*inch, 1.2*inch, 1.2*inch, 1.2*inch])
        projection_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495e')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (1, -1), 'LEFT'),
            ('ALIGN', (2, 0), (-1, -1), 'RIGHT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 9),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
            ('TOPPADDING', (0, 0), (-1, 0), 10),
            ('BACKGROUND', (0, 1), (-1, -2), colors.white),
            ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#34495e')),
            ('TEXTCOLOR', (0, -1), (-1, -1), colors.white),
            ('FONTNAME', (0, 1), (-1, -2), 'Helvetica'),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
            ('RIGHTPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 1), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 8),
            ('LINEBELOW', (0, 0), (-1, -2), 0.5, colors.HexColor('#bdc3c7')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -2), [colors.white, colors.HexColor('#f8f9fa')])
        ]))
        
        elements.append(projection_table)
        elements.append(Spacer(1, 0.3*inch))
        
        conclusion_text = f"""
        <b>Conclusion:</b> This bond ladder investment proposal provides a disciplined approach to fixed-income investing, 
        balancing yield optimization with risk management. The {weighted_avg_yield:.2f}% weighted average yield, 
        combined with systematic maturity spacing, positions the portfolio to generate consistent income while 
        maintaining flexibility for market opportunities.
        """
        elements.append(Paragraph(conclusion_text, body_style))
        
        # Build PDF with custom canvas
        doc.build(elements, canvasmaker=HeaderFooterCanvas)
        
        buffer.seek(0)
        return buffer
        
    except ImportError as e:
        st.error(f"Missing required library: {e}. Please install reportlab and matplotlib.")
        return None
    except Exception as e:
        st.error(f"Error generating PDF: {e}")
        return None





#==============================================================================================================================
#==============================================================================================================================


st.title("📊 Bond Ladder Analytics Dashboard")

# Initialize session state for bonds and logo
if 'bonds' not in st.session_state:
    st.session_state.bonds = pd.DataFrame(columns=['security_name', 'security_type', 'amount', 'yield', 'maturity'])
if 'logo_path' not in st.session_state:
    # Set default logo path here if you have a static logo file
    st.session_state.logo_path = "./logo.png"
    # Or use environment variable:
    # st.session_state.logo_path = os.getenv('BOND_LADDER_LOGO_PATH')
    st.session_state.logo_path = "./logo.png"

# Logo upload section
st.header("Report Configuration")



st.divider()

st.header("Bond Portfolio Input")

# CSV Template and Upload Section
col1, col2 = st.columns(2)

with col1:
    st.subheader("📥 Upload CSV")
    uploaded_file = st.file_uploader("Upload your bond portfolio CSV", type=['csv'], help="Upload a CSV file with your bond data")
    
    if uploaded_file is not None:
        try:
            uploaded_df = pd.read_csv(uploaded_file)
            
            # Validate required columns
            required_cols = ['amount', 'yield', 'maturity']
            optional_cols = ['security_name', 'security_type']
            
            missing_required = [col for col in required_cols if col not in uploaded_df.columns]
            
            if missing_required:
                st.error(f"Missing required columns: {', '.join(missing_required)}")
            else:
                # Add optional columns if missing
                for col in optional_cols:
                    if col not in uploaded_df.columns:
                        uploaded_df[col] = ''
                
                # Reorder columns to match expected format
                uploaded_df = uploaded_df[['security_name', 'security_type', 'amount', 'yield', 'maturity']]
                
                # Convert maturity to datetime
                uploaded_df['maturity'] = pd.to_datetime(uploaded_df['maturity'])
                
                # Update session state
                st.session_state.bonds = uploaded_df
                st.success(f"✅ Successfully loaded {len(uploaded_df)} bonds from CSV")
        except Exception as e:
            st.error(f"Error reading CSV: {str(e)}")

with col2:
    st.subheader("📄 Download Template")
    
    # Create template DataFrame
    template_data = pd.DataFrame({
        'security_name': ['US Treasury 5Y Note', 'Corporate Bond XYZ', 'Municipal Bond ABC'],
        'security_type': ['Treasury', 'Corporate', 'Municipal'],
        'amount': [10000.00, 15000.00, 12000.00],
        'yield': [4.50, 5.25, 3.75],
        'maturity': ['2026-12-31', '2028-06-30', '2027-03-15']
    })
    
    # Convert to CSV
    csv_template = template_data.to_csv(index=False)
    
    st.download_button(
        label="📥 Download CSV Template",
        data=csv_template,
        file_name="bond_ladder_template.csv",
        mime="text/csv",
        help="Download a template CSV file to fill in your bond data",
        use_container_width=True
    )
    
    with st.expander("ℹ️ CSV Format Help"):
        st.markdown("""
        **Required Columns:**
        - `amount`: Investment amount (e.g., 10000.00)
        - `yield`: Annual yield percentage (e.g., 4.50)
        - `maturity`: Maturity date (YYYY-MM-DD format)
        
        **Optional Columns:**
        - `security_name`: Name of the bond
        - `security_type`: Treasury, Municipal, or Corporate
        
        **Example:**
        ```
        security_name,security_type,amount,yield,maturity
        US Treasury 5Y,Treasury,10000.00,4.50,2026-12-31
        ```
        """)

st.divider()

# Editable dataframe
col1, col2 = st.columns([4, 1])

with col1:
    st.write("Enter or edit your bonds below:")
    
with col2:
    num_bonds = st.number_input("Number of bonds", min_value=1, max_value=50, value=len(st.session_state.bonds) if len(st.session_state.bonds) > 0 else 5, step=1)

# Create default data if needed
if len(st.session_state.bonds) == 0 or len(st.session_state.bonds) != num_bonds:
    default_data = []
    for i in range(num_bonds):
        default_data.append({
            'security_name': '',
            'security_type': '',
            'amount': 10000.0,
            'yield': 4.0 + i * 0.5,
            'maturity': datetime.now() + timedelta(days=365 * (i + 1))
        })
    st.session_state.bonds = pd.DataFrame(default_data)

# Use data editor for inline editing
edited_df = st.data_editor(
    st.session_state.bonds,
    column_config={
        "security_name": st.column_config.TextColumn(
            "Security Name",
            help="Optional: e.g., US Treasury, Corporate Bond name",
            max_chars=100
        ),
        "security_type": st.column_config.SelectboxColumn(
            "Security Type",
            help="Choose a bond category",
            options=["Treasury", "Municipal", "Corporate"],
            default="Treasury",
            required=False
        ),
        "amount": st.column_config.NumberColumn(
            "Invested Amount ($)",
            min_value=0.0,
            format="$%.2f",
            required=True
        ),
        "yield": st.column_config.NumberColumn(
            "Yield (%)",
            min_value=0.0,
            max_value=100.0,
            format="%.2f%%",
            required=True
        ),
        "maturity": st.column_config.DateColumn(
            "Maturity Date",
            min_value=datetime.now().date(),
            format="YYYY-MM-DD",
            required=True
        ),
    },
    hide_index=False,
    num_rows="fixed",
    use_container_width=True
)

# Update session state
st.session_state.bonds = edited_df

# Check if we have valid data
if len(edited_df) == 0 or edited_df[['amount', 'yield', 'maturity']].isnull().any().any():
    st.info("Please fill in all required bond details (Amount, Yield, Maturity) to see analytics")
else:
    # Create working DataFrame
    df = edited_df.copy()
    df['name'] = [f"Bond {i+1}" for i in range(len(df))]
    df['maturity'] = pd.to_datetime(df['maturity'])
    df['years_to_maturity'] = (df['maturity'] - pd.Timestamp.now()).dt.days / 365.25
    df['annual_income'] = df['amount'] * df['yield'] / 100
    df['maturity_value'] = df['amount']
    
    # Fill empty security fields with defaults for display
    df['security_name'] = df['security_name'].fillna('').replace('', '-')
    df['security_type'] = df['security_type'].fillna('').replace('', '-')
    
    # Sort by maturity date
    df = df.sort_values('maturity').reset_index(drop=True)
    df['name'] = [f"Bond {i+1}" for i in range(len(df))]
    
    st.divider()
    
    # Key Metrics
    st.header("Portfolio Summary")
    
    col1, col2, col3, col4, col5 = st.columns([1, 1, 1, 1, 1])
    
    total_invested = df['amount'].sum()
    total_annual_income = df['annual_income'].sum()
    weighted_avg_yield = (df['amount'] * df['yield']).sum() / total_invested
    avg_maturity = df['years_to_maturity'].mean()
    
    with col1:
        st.metric("Total Invested", f"${total_invested:,.2f}")
    with col2:
        st.metric("Total Annual Income", f"${total_annual_income:,.2f}")
    with col3:
        st.metric("Weighted Avg Yield", f"{weighted_avg_yield:.2f}%")
    with col4:
        st.metric("Avg Years to Maturity", f"{avg_maturity:.2f}")
    
    # Calculate duration for PDF
    total_pv = df['amount'].sum()
    weighted_time = (df['amount'] * df['years_to_maturity']).sum()
    duration = weighted_time / total_pv
    
    with col5:
        # PDF Export Button
        pdf_buffer = generate_pdf_report(df, total_invested, total_annual_income, weighted_avg_yield, avg_maturity, duration, st.session_state.logo_path)
        if pdf_buffer:
            st.download_button(
                label="📄 Export to PDF",
                data=pdf_buffer,
                file_name=f"bond_ladder_report_{datetime.now().strftime('%Y%m%d')}.pdf",
                mime="application/pdf",
                use_container_width=True
            )
    
    # Visualizations
    st.header("Analytics")
    
    tab1, tab2, tab3, tab4 = st.tabs(["Cash Flow Timeline", "Maturity Distribution", "Yield Analysis", "Ladder Visualization"])
    
    with tab1:
        # Cash flow chart showing maturities over time
        fig_timeline = go.Figure()
        
        fig_timeline.add_trace(go.Scatter(
            x=df['maturity'],
            y=df['amount'],
            mode='markers+lines',
            marker=dict(size=12, color=df['yield'], colorscale='Viridis', 
                       showscale=True, colorbar=dict(title="Yield %")),
            text=df['name'],
            hovertemplate='<b>%{text}</b><br>Amount: $%{y:,.2f}<br>Date: %{x}<extra></extra>'
        ))
        
        fig_timeline.update_layout(
            title="Bond Maturity Timeline",
            xaxis_title="Maturity Date",
            yaxis_title="Invested Amount ($)",
            hovermode='closest',
            height=400
        )
        
        st.plotly_chart(fig_timeline, use_container_width=True)
    
    with tab2:
        # Maturity distribution by year
        df['maturity_year'] = df['maturity'].dt.year
        maturity_by_year = df.groupby('maturity_year')['amount'].sum().reset_index()
        
        fig_maturity = px.bar(
            maturity_by_year,
            x='maturity_year',
            y='amount',
            title="Investment Amount by Maturity Year",
            labels={'maturity_year': 'Maturity Year', 'amount': 'Total Amount ($)'},
            color='amount',
            color_continuous_scale='Blues'
        )
        
        fig_maturity.update_layout(height=400)
        st.plotly_chart(fig_maturity, use_container_width=True)
    
    with tab3:
        # Yield analysis
        col1, col2 = st.columns(2)
        
        with col1:
            fig_yield = px.bar(
                df,
                x='name',
                y='yield',
                title="Yield by Bond",
                labels={'name': 'Bond', 'yield': 'Yield (%)'},
                color='yield',
                color_continuous_scale='RdYlGn'
            )
            fig_yield.update_layout(height=400)
            st.plotly_chart(fig_yield, use_container_width=True)
        
        with col2:
            fig_income = px.pie(
                df,
                values='annual_income',
                names='name',
                title="Annual Income Distribution"
            )
            fig_income.update_layout(height=400)
            st.plotly_chart(fig_income, use_container_width=True)
    
    with tab4:
        # Ladder visualization showing rungs
        fig_ladder = go.Figure()
        
        for idx, row in df.iterrows():
            fig_ladder.add_trace(go.Bar(
                x=[row['amount']],
                y=[row['name']],
                orientation='h',
                name=row['name'],
                text=f"${row['amount']:,.0f} @ {row['yield']:.2f}%",
                textposition='inside',
                hovertemplate=f"<b>{row['name']}</b><br>" +
                             f"Amount: ${row['amount']:,.2f}<br>" +
                             f"Yield: {row['yield']:.2f}%<br>" +
                             f"Maturity: {row['maturity'].strftime('%Y-%m-%d')}<extra></extra>"
            ))
        
        fig_ladder.update_layout(
            title="Bond Ladder Rungs (Ordered by Maturity)",
            xaxis_title="Invested Amount ($)",
            yaxis_title="",
            showlegend=False,
            height=max(400, len(df) * 50)
        )
        
        st.plotly_chart(fig_ladder, use_container_width=True)
    
    # Additional Analytics
    st.header("Advanced Analytics")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Income Projection")
        
        # Calculate total income to maturity
        df['total_income_to_maturity'] = df['annual_income'] * df['years_to_maturity']
        df['total_return'] = df['amount'] + df['total_income_to_maturity']
        
        projection_df = df[['name', 'amount', 'annual_income', 'years_to_maturity', 'total_income_to_maturity', 'total_return']].copy()
        projection_df.columns = ['Bond', 'Invested ($)', 'Annual Income ($)', 'Years', 'Income to Maturity ($)', 'Total Return ($)']
        
        st.dataframe(
            projection_df.style.format({
                'Invested ($)': '${:,.2f}',
                'Annual Income ($)': '${:,.2f}',
                'Years': '{:.2f}',
                'Income to Maturity ($)': '${:,.2f}',
                'Total Return ($)': '${:,.2f}'
            }),
            use_container_width=True,
            hide_index=True
        )
        
        st.metric("Total Projected Income", f"${df['total_income_to_maturity'].sum():,.2f}")
    
    with col2:
        st.subheader("Duration Analysis")
        
        # Calculate Macaulay duration (simplified)
        total_pv = df['amount'].sum()
        weighted_time = (df['amount'] * df['years_to_maturity']).sum()
        duration_calc = weighted_time / total_pv
        
        st.metric("Portfolio Duration (years)", f"{duration_calc:.2f}")
        st.caption("Simplified duration calculation based on time to maturity")
        
        # Maturity gap analysis
        if len(df) > 1:
            df_sorted = df.sort_values('maturity')
            gaps = df_sorted['maturity'].diff().dt.days / 365.25
            avg_gap = gaps.mean()
            max_gap = gaps.max()
            min_gap = gaps[gaps > 0].min() if any(gaps > 0) else 0
            
            st.metric("Average Maturity Gap (years)", f"{avg_gap:.2f}")
            st.caption("Average time between bond maturities")
            
            col_a, col_b = st.columns(2)
            with col_a:
                st.metric("Min Gap", f"{min_gap:.2f} yrs")
            with col_b:
                st.metric("Max Gap", f"{max_gap:.2f} yrs")