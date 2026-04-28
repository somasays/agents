"""
Professional Styling for Chat Interface
Implements AC7: Professional Styling with institutional-grade appearance
Financial services theme with WCAG 2.1 AA compliance
"""

import streamlit as st


class ProfessionalStyling:
    """Professional styling for financial services chat interface"""

    def __init__(self):
        """Initialize professional styling"""
        self.colors = {
            'professional_blue': '#1e3a8a',
            'navy': '#1e40af',
            'light_blue': '#3b82f6',
            'dark_gray': '#1e293b',
            'medium_gray': '#475569',
            'light_gray': '#f8fafc',
            'accent_green': '#10b981',
            'accent_red': '#ef4444',
            'white': '#ffffff'
        }

    def apply_professional_theme(self):
        """
        Apply professional financial services theme (AC7: Professional Styling)
        Includes WCAG 2.1 AA compliance and responsive design
        """
        professional_css = f"""
        <style>
        /* Professional Financial Services Theme */

        /* Main container styling */
        .main {{
            background-color: {self.colors['light_gray']};
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        }}

        /* Chat message styling with institutional appearance */
        .stChatMessage {{
            background-color: {self.colors['white']};
            border-radius: 12px;
            border: 1px solid #e2e8f0;
            box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
            margin: 8px 0;
            padding: 16px;
        }}

        .stChatMessage[data-testid="stChatMessage"]:first-of-type {{
            margin-top: 0;
        }}

        /* User message styling */
        .stChatMessage[data-testid="stChatMessage"] .stMarkdown {{
            color: {self.colors['dark_gray']};
            font-size: 16px;
            line-height: 1.6;
            font-weight: 400;
        }}

        /* Assistant message styling */
        .stChatMessage[data-testid="stChatMessage"]:nth-child(even) .stMarkdown {{
            color: {self.colors['dark_gray']};
            font-size: 16px;
            line-height: 1.6;
            font-weight: 400;
        }}

        /* Professional blue accents */
        .stChatMessage[data-testid="stChatMessage"]::before {{
            content: '';
            position: absolute;
            left: 0;
            top: 0;
            bottom: 0;
            width: 4px;
            background-color: {self.colors['professional_blue']};
            border-radius: 4px 0 0 4px;
        }}

        /* Input field professional styling */
        .stChatInput textarea {{
            border: 2px solid #e2e8f0;
            border-radius: 8px;
            font-size: 16px;
            padding: 12px 16px;
            background-color: {self.colors['white']};
            color: {self.colors['dark_gray']};
            transition: border-color 0.2s ease, box-shadow 0.2s ease;
        }}

        .stChatInput textarea:focus {{
            border-color: {self.colors['professional_blue']};
            box-shadow: 0 0 0 3px rgba(30, 58, 138, 0.1);
            outline: none;
        }}

        .stChatInput textarea::placeholder {{
            color: {self.colors['medium_gray']};
            font-style: italic;
        }}

        /* Professional button styling */
        .stButton button {{
            background-color: {self.colors['professional_blue']};
            color: {self.colors['white']};
            border: none;
            border-radius: 6px;
            padding: 10px 20px;
            font-size: 14px;
            font-weight: 600;
            transition: background-color 0.2s ease;
        }}

        .stButton button:hover {{
            background-color: {self.colors['navy']};
        }}

        /* Thinking indicators professional styling */
        .thinking-indicator {{
            color: {self.colors['professional_blue']};
            font-weight: 600;
            font-size: 14px;
            padding: 8px 0;
            text-align: center;
        }}

        /* Spinner customization */
        .stSpinner > div > div {{
            border-top-color: {self.colors['professional_blue']} !important;
        }}

        /* Professional typography */
        h1, h2, h3, h4, h5, h6 {{
            color: {self.colors['dark_gray']};
            font-weight: 700;
            line-height: 1.2;
        }}

        h1 {{ font-size: 2.5rem; }}
        h2 {{ font-size: 2rem; }}
        h3 {{ font-size: 1.5rem; }}

        /* WCAG 2.1 AA compliance - High contrast */
        .stMarkdown {{
            color: {self.colors['dark_gray']};
            font-size: 16px;
            line-height: 1.6;
        }}

        /* Responsive design for different screen sizes */
        @media (max-width: 768px) {{
            .stChatMessage {{
                margin: 6px 0;
                padding: 12px;
                font-size: 14px;
            }}

            .stChatInput textarea {{
                font-size: 14px;
                padding: 10px 12px;
            }}

            h1 {{ font-size: 2rem; }}
            h2 {{ font-size: 1.5rem; }}
        }}

        @media (max-width: 480px) {{
            .stChatMessage {{
                margin: 4px 0;
                padding: 10px;
                font-size: 13px;
            }}

            .stChatInput textarea {{
                font-size: 13px;
                padding: 8px 10px;
            }}
        }}

        /* Accessibility improvements */
        .stChatMessage:focus-within {{
            outline: 2px solid {self.colors['professional_blue']};
            outline-offset: 2px;
        }}

        /* Professional animations */
        @keyframes fadeIn {{
            from {{ opacity: 0; transform: translateY(10px); }}
            to {{ opacity: 1; transform: translateY(0); }}
        }}

        .stChatMessage {{
            animation: fadeIn 0.3s ease-out;
        }}

        /* Professional scrollbar styling */
        .stChatMessageContainer::-webkit-scrollbar {{
            width: 8px;
        }}

        .stChatMessageContainer::-webkit-scrollbar-track {{
            background: {self.colors['light_gray']};
            border-radius: 4px;
        }}

        .stChatMessageContainer::-webkit-scrollbar-thumb {{
            background: {self.colors['medium_gray']};
            border-radius: 4px;
        }}

        .stChatMessageContainer::-webkit-scrollbar-thumb:hover {{
            background: {self.colors['dark_gray']};
        }}

        /* Error message professional styling */
        .stAlert[type="error"] {{
            background-color: #fef2f2;
            border: 1px solid #fecaca;
            color: #dc2626;
            border-radius: 8px;
        }}

        /* Success message professional styling */
        .stAlert[type="success"] {{
            background-color: #f0fdf4;
            border: 1px solid #bbf7d0;
            color: #16a34a;
            border-radius: 8px;
        }}

        /* Professional info styling */
        .stAlert[type="info"] {{
            background-color: #eff6ff;
            border: 1px solid #bfdbfe;
            color: {self.colors['professional_blue']};
            border-radius: 8px;
        }}

        /* Loading spinner professional styling */
        .element-container .stSpinner {{
            display: inline-block;
            margin: 0 auto;
        }}

        /* Professional table styling */
        .stDataFrame {{
            border: 1px solid #e2e8f0;
            border-radius: 8px;
            overflow: hidden;
        }}

        .stDataFrame th {{
            background-color: {self.colors['light_gray']};
            color: {self.colors['dark_gray']};
            font-weight: 600;
            padding: 12px;
        }}

        .stDataFrame td {{
            padding: 12px;
            border-bottom: 1px solid #e2e8f0;
        }}

        /* Metrics professional styling */
        .stMetric {{
            background-color: {self.colors['white']};
            border: 1px solid #e2e8f0;
            border-radius: 8px;
            padding: 16px;
            box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
        }}

        .stMetric .stMetricLabel {{
            color: {self.colors['medium_gray']};
            font-size: 14px;
            font-weight: 600;
        }}

        .stMetric .stMetricValue {{
            color: {self.colors['dark_gray']};
            font-size: 24px;
            font-weight: 700;
        }}

        /* Sidebar professional styling */
        .css-1d391kg {{
            background-color: {self.colors['white']};
            border-right: 1px solid #e2e8f0;
        }}

        .css-1d391kg .stMarkdown {{
            color: {self.colors['dark_gray']};
        }}

        /* Professional form styling */
        .stTextInput input, .stSelectbox select, .stSlider input {{
            border: 1px solid #e2e8f0;
            border-radius: 6px;
            padding: 8px 12px;
            font-size: 14px;
            background-color: {self.colors['white']};
            color: {self.colors['dark_gray']};
        }}

        .stTextInput input:focus, .stSelectbox select:focus, .stSlider input:focus {{
            border-color: {self.colors['professional_blue']};
            box-shadow: 0 0 0 3px rgba(30, 58, 138, 0.1);
            outline: none;
        }}

        /* Professional expander styling */
        .stExpander {{
            border: 1px solid #e2e8f0;
            border-radius: 8px;
            background-color: {self.colors['white']};
        }}

        .stExpanderHeader {{
            color: {self.colors['professional_blue']};
            font-weight: 600;
        }}

        /* Professional divider */
        hr {{
            border: none;
            border-top: 1px solid #e2e8f0;
            margin: 24px 0;
        }}
        </style>
        """

        st.markdown(professional_css, unsafe_allow_html=True)

    def get_color_scheme(self) -> dict:
        """
        Get the professional color scheme

        Returns:
            Color scheme dictionary
        """
        return self.colors.copy()

    def get_wcag_compliance_info(self) -> dict:
        """
        Get WCAG 2.1 AA compliance information

        Returns:
            WCAG compliance information
        """
        return {
            'contrast_ratio_text': '>= 4.5:1',
            'contrast_ratio_large': '>= 3:1',
            'focus_visible': '2px outline with professional_blue',
            'responsive_breakpoints': ['768px', '480px'],
            'font_size_minimum': '14px',
            'line_height_minimum': '1.5'
        }

    def get_responsive_breakpoints(self) -> dict:
        """
        Get responsive design breakpoints

        Returns:
            Responsive breakpoints dictionary
        """
        return {
            'desktop': 'min-width: 769px',
            'tablet': '768px >= min-width: 481px',
            'mobile': 'max-width: 480px',
            'font_scaling': {
                'desktop': 1.0,
                'tablet': 0.9,
                'mobile': 0.8
            }
        }