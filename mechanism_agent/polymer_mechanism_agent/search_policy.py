"""Translate user stopping criteria to existing generator limits."""
def search_limits(*,mode='min_paths',path_count=1,depth=None,timeout_enabled=False,timeout_seconds=None):
 if mode not in ('fixed_depth','min_paths'):raise ValueError('Choose fixed_depth or min_paths')
 if type(path_count) is not int or not 1<=path_count<=100:raise ValueError('path_count must be 1..100')
 if mode=='fixed_depth' and depth is None:raise ValueError('固定深度模式需要指定深度')
 effective_depth=12 if depth is None else depth
 if type(effective_depth) is not int or not 1<=effective_depth<=24:raise ValueError('depth must be 1..24')
 if type(timeout_enabled) is not bool:raise ValueError('timeout_enabled must be boolean')
 if timeout_enabled and (type(timeout_seconds) is not int or timeout_seconds<=0):raise ValueError('开启超时需要明确的正整数时限（秒）')
 return {'depth':effective_depth,'stop_after_paths':path_count if mode=='min_paths' else 2147483647,'max_paths':max(16,path_count),'time_budget_seconds':timeout_seconds if timeout_enabled else None}
