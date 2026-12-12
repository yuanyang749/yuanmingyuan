"""Select the Traditional Chinese face for the three-character tablet on the southern hall."""
from fontTools import subset
subset.main(['/System/Library/Fonts/Supplemental/Songti.ttc','--font-number=2','--text=圓明園','--output-file=work/tablet.ttf'])
