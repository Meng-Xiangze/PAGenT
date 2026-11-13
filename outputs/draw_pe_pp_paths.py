"""Legacy drawing entry point; authoritative expressions now come from region graphs."""
from pathlib import Path
import runpy
if __name__ == '__main__':
    runpy.run_path(str(Path(__file__).with_name('draw_pe_pp_region_mobile.py')), run_name='__main__')
