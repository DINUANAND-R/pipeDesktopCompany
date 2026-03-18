"""
Fixed PDF Invoice Generator for Ajantha plast & Sri Ambal Pipes
"""
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from datetime import datetime
import config
import os


class PDFInvoiceGenerator:
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self.setup_custom_styles()
    
    def setup_custom_styles(self):
        """Setup custom paragraph styles"""
        # Company name style
        self.styles.add(ParagraphStyle(
            name='CompanyName',
            parent=self.styles['Heading1'],
            fontSize=20,
            textColor=colors.HexColor('#1f4788'),
            alignment=TA_CENTER,
            spaceAfter=6
        ))
        
        # Company info style
        self.styles.add(ParagraphStyle(
            name='CompanyInfo',
            parent=self.styles['Normal'],
            fontSize=9,
            alignment=TA_CENTER,
            spaceAfter=12
        ))
        
        # Invoice title style
        self.styles.add(ParagraphStyle(
            name='InvoiceTitle',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#1f4788'),
            alignment=TA_CENTER,
            spaceAfter=12
        ))
        
        # Section header style
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Normal'],
            fontSize=11,
            textColor=colors.HexColor('#1f4788'),
            fontName='Helvetica-Bold',
            spaceAfter=6
        ))
        
        # Right aligned style
        self.styles.add(ParagraphStyle(
            name='RightAlign',
            parent=self.styles['Normal'],
            alignment=TA_RIGHT
        ))
    
    def generate_invoice(self, invoice_data: dict, output_path: str) -> bool:
        """
        Generate PDF invoice
        invoice_data should contain: invoice_number, date, customer info, items, total_amount
        """
        try:
            # Create PDF document
            doc = SimpleDocTemplate(
                output_path,
                pagesize=A4,
                rightMargin=0.75*inch,
                leftMargin=0.75*inch,
                topMargin=0.75*inch,
                bottomMargin=0.75*inch
            )
            
            # Container for PDF elements
            elements = []
            
            # Add company header
            elements.extend(self._create_header())
            
            # Add invoice title and number
            elements.append(Paragraph("INVOICE", self.styles['InvoiceTitle']))
            elements.append(Paragraph(
                f"Invoice #: {invoice_data['invoice_number']}", 
                self.styles['Normal']
            ))
            
            # Format date
            try:
                if isinstance(invoice_data.get('date'), str):
                    invoice_date = datetime.fromisoformat(invoice_data['date'].replace('Z', '+00:00'))
                else:
                    invoice_date = invoice_data.get('date', datetime.now())
            except:
                invoice_date = datetime.now()
            
            elements.append(Paragraph(
                f"Date: {invoice_date.strftime(config.DISPLAY_DATE_FORMAT)}", 
                self.styles['Normal']
            ))
            elements.append(Spacer(1, 0.3*inch))
            
            # Add customer information
            elements.extend(self._create_customer_section(invoice_data))
            elements.append(Spacer(1, 0.3*inch))
            
            # Add items table
            elements.extend(self._create_items_table(invoice_data.get('items', [])))
            elements.append(Spacer(1, 0.2*inch))
            
            # Add totals
            elements.extend(self._create_totals_section(invoice_data))
            elements.append(Spacer(1, 0.3*inch))
            
            # Add payment information
            elements.extend(self._create_payment_section(invoice_data))
            
            # Add footer
            elements.append(Spacer(1, 0.5*inch))
            elements.extend(self._create_footer())
            
            # Build PDF
            doc.build(elements)
            return True
            
        except Exception as e:
            print(f"Error generating PDF: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def _create_header(self):
        """Create company header"""
        elements = []
        
        # Company name
        elements.append(Paragraph(config.COMPANY_NAME, self.styles['CompanyName']))
        
        # Company info
        company_info = f"{config.COMPANY_ADDRESS}<br/>"
        company_info += f"Phone: {config.COMPANY_PHONE} | Email: {config.COMPANY_EMAIL}"
        elements.append(Paragraph(company_info, self.styles['CompanyInfo']))
        elements.append(Spacer(1, 0.2*inch))
        
        # Horizontal line
        line_table = Table([['']], colWidths=[7*inch])
        line_table.setStyle(TableStyle([
            ('LINEABOVE', (0, 0), (-1, 0), 2, colors.HexColor('#1f4788')),
        ]))
        elements.append(line_table)
        elements.append(Spacer(1, 0.2*inch))
        
        return elements
    
    def _create_customer_section(self, invoice_data):
        """Create customer information section"""
        elements = []
        
        elements.append(Paragraph("BILL TO:", self.styles['SectionHeader']))
        
        customer_info = f"<b>{invoice_data.get('customer_name', 'N/A')}</b><br/>"
        if invoice_data.get('customer_address'):
            customer_info += f"{invoice_data['customer_address']}<br/>"
        customer_info += f"Phone: {invoice_data.get('customer_phone', 'N/A')}"
        if invoice_data.get('customer_email'):
            customer_info += f"<br/>Email: {invoice_data['customer_email']}"
        
        elements.append(Paragraph(customer_info, self.styles['Normal']))
        
        return elements
    
    def _create_items_table(self, items):
        """Create items table"""
        elements = []
        
        if not items:
            elements.append(Paragraph("No items", self.styles['Normal']))
            return elements
        
        # Table header
        table_data = [[
            'S.No',
            'Item Description',
            'Specifications',
            'Qty',
            'Unit Price',
            'Amount'
        ]]
        
        # Table rows
        for idx, item in enumerate(items, 1):
            # Create item description
            description = f"{item.get('pipe_name', 'N/A')}"
            
            # Create specifications
            specs = f"{item.get('pipe_type', 'N/A')}"
            specs += f"\n{item.get('material', 'N/A')}"
            if item.get('diameter') and item.get('length'):
                specs += f"\nØ{item.get('diameter')} x {item.get('length')}"
            
            # Calculate subtotal
            subtotal = item.get('subtotal', item['quantity'] * item['unit_price'])
            
            table_data.append([
                str(idx),
                description,
                specs,
                str(item['quantity']),
                f"{config.CURRENCY_SYMBOL}{item['unit_price']:.2f}",
                f"{config.CURRENCY_SYMBOL}{subtotal:.2f}"
            ])
        
        # Create table
        table = Table(table_data, colWidths=[0.5*inch, 2*inch, 1.8*inch, 0.6*inch, 1*inch, 1.1*inch])
        
        # Table style
        table.setStyle(TableStyle([
            # Header style
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1f4788')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            
            # Body style
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
            ('ALIGN', (0, 1), (0, -1), 'CENTER'),  # S.No center
            ('ALIGN', (3, 1), (3, -1), 'CENTER'),  # Qty center
            ('ALIGN', (4, 1), (-1, -1), 'RIGHT'),  # Prices right
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('TOPPADDING', (0, 1), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 8),
            
            # Grid
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        
        elements.append(table)
        
        return elements
    
    def _create_totals_section(self, invoice_data):
        """Create totals section with GST breakdown"""
        elements = []
        
        # Get amounts from invoice data
        subtotal = invoice_data.get('subtotal', invoice_data.get('total_amount', 0))
        discount_amount = invoice_data.get('discount_amount', 0)
        gst_amount = invoice_data.get('gst_amount', 0)
        cgst_amount = invoice_data.get('cgst_amount', 0)
        sgst_amount = invoice_data.get('sgst_amount', 0)
        total_amount = invoice_data.get('total_amount', 0)
        
        # Create totals table (right-aligned)
        totals_data = [
            ['Subtotal:', f"{config.CURRENCY_SYMBOL}{subtotal:.2f}"],
        ]
        
        # Add discount if applicable
        if discount_amount > 0:
            discount_type = invoice_data.get('discount_type', '')
            totals_data.append([f'Discount ({discount_type}):', f"-{config.CURRENCY_SYMBOL}{discount_amount:.2f}"])
            amount_after_discount = subtotal - discount_amount
            totals_data.append(['After Discount:', f"{config.CURRENCY_SYMBOL}{amount_after_discount:.2f}"])
        
        # Add GST if applicable
        if config.ENABLE_GST and gst_amount > 0:
            if cgst_amount > 0 and sgst_amount > 0:
                totals_data.append([f'CGST ({config.CGST_RATE*100:.0f}%):', f"{config.CURRENCY_SYMBOL}{cgst_amount:.2f}"])
                totals_data.append([f'SGST ({config.SGST_RATE*100:.0f}%):', f"{config.CURRENCY_SYMBOL}{sgst_amount:.2f}"])
            else:
                totals_data.append([f'GST ({config.GST_RATE*100:.0f}%):', f"{config.CURRENCY_SYMBOL}{gst_amount:.2f}"])
        
        # Total
        totals_data.append(['Grand Total:', f"{config.CURRENCY_SYMBOL}{total_amount:.2f}"])
        
        totals_table = Table(totals_data, colWidths=[1.8*inch, 1.2*inch], hAlign='RIGHT')
        totals_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
            ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
            ('FONTNAME', (0, 0), (-1, -2), 'Helvetica'),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -2), 10),
            ('FONTSIZE', (0, -1), (-1, -1), 12),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('LINEABOVE', (0, -1), (-1, -1), 2, colors.black),
        ]))
        
        elements.append(totals_table)
        
        return elements
    
    def _create_payment_section(self, invoice_data):
        """Create payment information section"""
        elements = []
        
        payment_status = invoice_data.get('payment_status', 'Pending')
        payment_method = invoice_data.get('payment_method', 'N/A')
        
        payment_info = f"<b>Payment Status:</b> {payment_status}"
        if payment_method and payment_method != 'N/A':
            payment_info += f"<br/><b>Payment Method:</b> {payment_method}"
        
        elements.append(Paragraph(payment_info, self.styles['Normal']))
        
        return elements
    
    def _create_footer(self):
        """Create invoice footer"""
        elements = []
        
        footer_text = "<i>Thank you for your business!</i>"
        elements.append(Paragraph(footer_text, self.styles['CompanyInfo']))
        
        # Horizontal line
        line_table = Table([['']], colWidths=[7*inch])
        line_table.setStyle(TableStyle([
            ('LINEABOVE', (0, 0), (-1, 0), 1, colors.grey),
        ]))
        elements.append(line_table)
        
        terms = "<font size=8>Terms & Conditions: Payment due within 30 days. "
        terms += "Please make checks payable to " + config.COMPANY_NAME + ".</font>"
        elements.append(Paragraph(terms, self.styles['Normal']))
        
        return elements


def generate_invoice_pdf(invoice_data: dict, output_dir: str = "invoices") -> str:
    """
    Convenience function to generate invoice PDF
    Returns: path to generated PDF file
    """
    try:
        # Create output directory if it doesn't exist
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        # Generate filename
        invoice_number = invoice_data.get('invoice_number', 'UNKNOWN')
        filename = f"{invoice_number}.pdf"
        output_path = os.path.join(output_dir, filename)
        
        # Generate PDF
        generator = PDFInvoiceGenerator()
        success = generator.generate_invoice(invoice_data, output_path)
        
        if success:
            return output_path
        else:
            return ""
    except Exception as e:
        print(f"Error in generate_invoice_pdf: {e}")
        import traceback
        traceback.print_exc()
        return ""


def generate_quotation_pdf(quotation_data: dict, output_dir: str = "quotations") -> str:
    """
    Generate a professional PDF quotation document.
    Returns: path to generated PDF file
    """
    try:
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

        quotation_number = quotation_data.get('quotation_number', 'UNKNOWN')
        filename = f"{quotation_number}.pdf"
        output_path = os.path.join(output_dir, filename)

        doc = SimpleDocTemplate(output_path, pagesize=A4,
                                rightMargin=0.75*inch, leftMargin=0.75*inch,
                                topMargin=0.75*inch, bottomMargin=0.75*inch)
        styles = getSampleStyleSheet()
        elements = []

        # Company header
        elements.append(Paragraph(config.COMPANY_NAME, ParagraphStyle(
            'CompanyName', parent=styles['Heading1'], fontSize=20,
            textColor=colors.HexColor('#1f4788'), alignment=TA_CENTER, spaceAfter=6)))
        company_info = f"{config.COMPANY_ADDRESS}<br/>Phone: {config.COMPANY_PHONE} | Email: {config.COMPANY_EMAIL}"
        elements.append(Paragraph(company_info, ParagraphStyle(
            'CompanyInfo', parent=styles['Normal'], fontSize=9, alignment=TA_CENTER, spaceAfter=12)))

        # Blue line
        line = Table([['']], colWidths=[7*inch])
        line.setStyle(TableStyle([('LINEABOVE', (0, 0), (-1, 0), 2, colors.HexColor('#1f4788'))]))
        elements.append(line)
        elements.append(Spacer(1, 0.2*inch))

        # QUOTATION title
        elements.append(Paragraph("QUOTATION", ParagraphStyle(
            'QuoTitle', parent=styles['Heading2'], fontSize=16,
            textColor=colors.HexColor('#1f4788'), alignment=TA_CENTER, spaceAfter=10)))
        elements.append(Paragraph(f"Quotation #: {quotation_number}", styles['Normal']))
        try:
            q_date = datetime.fromisoformat(quotation_data.get('date', '')[:10])
            date_str = q_date.strftime(config.DISPLAY_DATE_FORMAT)
        except Exception:
            date_str = datetime.now().strftime(config.DISPLAY_DATE_FORMAT)
        elements.append(Paragraph(f"Date: {date_str}", styles['Normal']))
        elements.append(Paragraph(f"Valid for: 30 days", styles['Normal']))
        elements.append(Spacer(1, 0.3*inch))

        # Customer details
        elements.append(Paragraph("QUOTATION FOR:", ParagraphStyle(
            'SecHeader', parent=styles['Normal'], fontSize=11,
            textColor=colors.HexColor('#1f4788'), fontName='Helvetica-Bold', spaceAfter=6)))
        cust_info = f"<b>{quotation_data.get('customer_name', 'N/A')}</b><br/>"
        if quotation_data.get('customer_address'):
            cust_info += f"{quotation_data['customer_address']}<br/>"
        cust_info += f"Phone: {quotation_data.get('customer_phone', 'N/A')}"
        elements.append(Paragraph(cust_info, styles['Normal']))
        elements.append(Spacer(1, 0.3*inch))

        # Items table
        items = quotation_data.get('items', [])
        table_data = [['S.No', 'Product', 'Type/Material', 'Qty', 'Unit Price', 'Amount']]
        for idx, item in enumerate(items, 1):
            subtotal = item.get('subtotal', item['quantity'] * item['price'])
            table_data.append([
                str(idx), item.get('pipe_name', 'N/A'),
                f"{item.get('pipe_type', '')} / {item.get('material', '')}",
                str(item['quantity']),
                f"{config.CURRENCY_SYMBOL}{item['price']:.2f}",
                f"{config.CURRENCY_SYMBOL}{subtotal:.2f}"
            ])
        table = Table(table_data, colWidths=[0.5*inch, 2*inch, 1.8*inch, 0.6*inch, 1*inch, 1.1*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1f4788')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
            ('ALIGN', (3, 1), (3, -1), 'CENTER'),
            ('ALIGN', (4, 1), (-1, -1), 'RIGHT'),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('TOPPADDING', (0, 1), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        elements.append(table)
        elements.append(Spacer(1, 0.2*inch))

        # Total
        total_amount = quotation_data.get('total_amount', 0)
        totals_data = [['Total Amount:', f"{config.CURRENCY_SYMBOL}{total_amount:.2f}"]]
        totals_table = Table(totals_data, colWidths=[1.8*inch, 1.2*inch], hAlign='RIGHT')
        totals_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
            ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, -1), (-1, -1), 13),
            ('LINEABOVE', (0, -1), (-1, -1), 2, colors.black),
            ('TOPPADDING', (0, -1), (-1, -1), 8),
        ]))
        elements.append(totals_table)
        elements.append(Spacer(1, 0.5*inch))

        # Terms
        elements.append(Paragraph("<b>Terms & Conditions:</b>", styles['Normal']))
        elements.append(Paragraph(
            "1. Prices are valid for 30 days from quotation date.<br/>"
            "2. GST will be applicable as per government norms.<br/>"
            "3. Delivery timelines will be confirmed upon order placement.<br/>"
            "4. 50% advance payment required to confirm order.",
            ParagraphStyle('Terms', parent=styles['Normal'], fontSize=8, spaceAfter=10)
        ))

        # Footer
        elements.append(Spacer(1, 0.3*inch))
        elements.append(Paragraph("<i>Thank you for your enquiry! We look forward to your order.</i>",
                                   ParagraphStyle('Footer', parent=styles['Normal'], fontSize=9, alignment=TA_CENTER)))

        doc.build(elements)
        return output_path
    except Exception as e:
        print(f"Error generating quotation PDF: {e}")
        import traceback
        traceback.print_exc()
        return ""


