import numpy as np 
import pandas as pd
import pathlib, time, argparse


def parse_args():
    p=argparse.ArgumentParser(description="convert tick  csv to 5 min ohlc parquet  ")
    p.add_argument('in_csv',help="input csv with columns Timestamp,price,Size")
    p.add_argument('out_parquet',help="output parquet file")
    return p.parse_args()

def read_tick(path):
    return (pd.read_csv(path,parse_dates=['Timestamp'])
            .rename(columns=str.capitalize)
            .set_index('Timestamp')
            .sort_index()
            )

def tick_to_ohlc(df):
    agg={
        'Price':'ohlc',
        'Size':'sum'
    }
    bars=df.resample('5Min').agg(agg)
    bars.columns=['Open','High','Low','Close','Volume']
    return bars.dropna()

def main():
    args=parse_args()
    t0=time.time()
    raw=read_tick(args.in_csv)
    ohlc=tick_to_ohlc(raw)
    ohlc.to_parquet(args.out_parquet)
    elapsed= time.time()-t0
    print(f"Finished:{len(ohlc)} bars in {elapsed:.2f}s")
    print(f"Output shape: {ohlc.shape},file:{pathlib.Path(args.out_parquet).stat().st_size//1_000_000}MB")

if __name__=="__main__":
    main()