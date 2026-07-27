import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np

def create_skill_radar(scores: dict) -> plt.Figure:
    """
    Generates a dark-themed radar (spider) chart using Matplotlib and Seaborn.
    Returns a Matplotlib Figure object that can be rendered in Streamlit.
    """
    # Use seaborn to set a clean baseline style
    sns.set_theme(style="darkgrid")
    
    # Extract data
    categories = list(scores.keys())
    values = list(scores.values())
    
    # If the dictionary is empty or only has 1-2 elements, a radar chart won't form properly
    if len(categories) < 3:
        fig, ax = plt.subplots(figsize=(5, 5))
        fig.patch.set_alpha(0.0)
        ax.patch.set_alpha(0.0)
        ax.text(0.5, 0.5, "Not enough data for Radar Chart\nComplete more modules.", 
                horizontalalignment='center', verticalalignment='center', color="#E2E8F0")
        ax.axis('off')
        return fig

    num_vars = len(categories)
    
    # Compute angles for each axis in the polar plot
    angles = np.linspace(0, 2 * np.pi, num_vars, endpoint=False).tolist()
    
    # Complete the loop to close the circular shape
    values += values[:1]
    angles += angles[:1]
    
    # Initialize the figure with a polar projection
    fig, ax = plt.subplots(figsize=(6, 6), subplot_kw=dict(polar=True))
    
    # Make backgrounds transparent to blend with Streamlit's dark mode
    fig.patch.set_alpha(0.0)
    ax.patch.set_alpha(0.0)
    
    # Draw one axis per variable and add labels
    # Note: categories doesn't need the loop closed for xticks
    plt.xticks(angles[:-1], categories, color='#E2E8F0', size=11, fontweight='bold')
    
    # Set Y-labels (the concentric circles)
    ax.set_rlabel_position(0)
    plt.yticks([20, 40, 60, 80, 100], ["20", "40", "60", "80", "100"], color="#64748B", size=9)
    plt.ylim(0, 100)
    
    # Plot the outline
    ax.plot(angles, values, color='#818CF8', linewidth=2, linestyle='solid', marker='o', markersize=6, markerfacecolor='#C084FC')
    
    # Fill the area
    ax.fill(angles, values, color='#818CF8', alpha=0.3)
    
   # Style the grid lines and spine to match the tech aesthetic
    # Using a 0-1 RGBA tuple for white with 20% opacity
    ax.grid(color=(1.0, 1.0, 1.0, 0.2), linestyle='--', linewidth=0.5)
    ax.spines['polar'].set_color((1.0, 1.0, 1.0, 0.2))

    # Ensure labels don't get clipped
    plt.tight_layout()
    
    return fig