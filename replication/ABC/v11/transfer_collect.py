from collect import *
import collections
packages.clear()
packages.update({'js-joda':list(range(1,3)),'@js-joda/core':list(range(1,6)),'xdate':[0],'date-and-time':[0,1,2,3,4],'fecha':[1,2,3,4]})

def local(key):return key.replace('/','--')
def download_one(r):
    row={**r,'key':local(r['key'])}
    return fetch(row)
if __name__=='__main__':
    (W/'archives').mkdir(exist_ok=True)
    with ThreadPoolExecutor(5) as pool:
        records=read('transfer-releases.json') if (H/'transfer-releases.json').exists() else [x for z in pool.map(versions,packages) for x in z]
        print(Counter(r['pkg'] for r in records),flush=True)
        save('transfer-releases.json',records)
        dig={r['key']:h for r,h in zip(records,pool.map(download_one,records))}
        save('transfer-archives.json',dig);print('total',len(dig))
