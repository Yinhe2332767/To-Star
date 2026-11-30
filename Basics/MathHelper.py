# shortcut / math functions
def rl(arr): 
    """range(len(arr))"""
    return range(len(arr))

def li(arr): 
    """last index of arr (literally len(arr)-1)"""
    return len(arr) - 1

def tryLoadDict(dic, mtd, kw, failFc=None): 
    """try: mtd(dic[kw]) except: pass/failFc"""
    try: mtd(dic[kw])
    except: 
        failFc() if failFc else 1
        pass

def rtnTrue(): 
    """return True"""
    return True

def idleFc(p=0): 
    """return p"""
    return p

def instanceIn(tst, classes): 
    """Returns if tst is an instance of any class in classes"""
    for cls in classes: 
        if isinstance(tst,cls): return True #type:ignore
    return False

def cycleIdx(idx, lstL, processOverflow=True, includeEnd=False): 
    """Returns idx cycled in lst. Can turn off overflow processing (so like python integrated). Can include end (lstL) for inserts."""
    if lstL <= 0: return 0 if processOverflow else max(idx,0)
    i = idx
    while i < 0 : i += lstL+1 if includeEnd else lstL
    if processOverflow: 
        if includeEnd: 
            while i > lstL : i -= lstL+1
        else: 
            while i >= lstL : i -= lstL
    return i

# bi = []
# l = 3
# for i in range(l): 
#     ix = cycleIdx(-1,len(bi),True,False)
#     print(f'Inserting {i} at {ix}')
#     bi.insert(ix,i)
# print(bi)