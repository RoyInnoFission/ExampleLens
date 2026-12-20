from common import *
if __name__=='__main__':
    verify('forecast-lock.json');verify('design.json')
    lock('runner-lock.json',['forecast-lock.json','bridge.js','run11.py','runtime11.py'])
