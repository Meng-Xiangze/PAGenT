"""Compatibility entry point for the graph-derived A/F/port phone image."""
from pathlib import Path
import runpy
if __name__ == '__main__':
    runpy.run_path(str(Path(__file__).with_name('draw_pe_pp_region_mobile.py')), run_name='__main__')
