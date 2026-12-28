"""Timed fragments for the rotating type sequence. CSV keys use the 60 Hz project time base."""
import csv
from settings import ROOT
PATH=ROOT/'words.csv'
def read_fragments():
    with PATH.open(encoding='utf-8-sig',newline='') as file:
        rows=[(int(row['output_frame'])*.5,row['fragment'].strip().upper()) for row in csv.DictReader(file)]
    if not rows or any(not valid_word(w) for _,w in rows):
        raise ValueError('Check the spelling and character set in words.csv')
    return sorted(rows)
def valid_word(word):
    return 1<=len(word)<=32 and all(c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZÄÜÖ!?., ' for c in word)
FRAGMENTS=read_fragments()
def current_fragment(n):
    return max((i for i,(start,_) in enumerate(FRAGMENTS) if start*2<=n),default=0)
def write_fragments():
    tmp=PATH.with_suffix('.tmp')
    with tmp.open('w',encoding='utf-8',newline='') as file:
        out=csv.writer(file)
        out.writerow(['output_frame','fragment'])
        out.writerows((int(f*2),word) for f,word in FRAGMENTS)
    tmp.replace(PATH)
