"""Build report figures/tables from frozen data and logs; never train models."""
import hashlib,json,re,shutil
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'reports/figures/coursework_main'
REPORT=ROOT/'reports/00_Coursework_Main_Report.md'

def read(p):return json.loads(p.read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def num(value,digits=6):return f'{value:.{digits}f}'.replace('.',',')
def md_table(headers,rows):
    return '| '+' | '.join(headers)+' |\n|'+ '|'.join(['---']*len(headers))+'|\n'+''.join('| '+' | '.join(str(v) for v in row)+' |\n' for row in rows)
def save(fig,name):fig.savefig(OUT/name,dpi=200,bbox_inches='tight',facecolor='white');plt.close(fig)


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.titleweight':'bold'})
    manifest=read(ROOT/'artifacts/releases/aapl-research-residual-v1/manifest.json')['semantic']
    snapshot=ROOT/manifest['snapshot']
    if sha(snapshot)!=manifest['files_sha256'][manifest['snapshot']]:raise ValueError('Snapshot changed')
    data=pd.read_csv(snapshot,float_precision='round_trip');data['date']=pd.to_datetime(data.date)
    comparison=ROOT/'reports/tables/TV6_Final_Comparison.csv';horizons=ROOT/'reports/tables/TV6_Final_Per_Horizon.csv';seeds=ROOT/'reports/tables/TV6_Final_Per_Seed.csv'
    provenance=read(ROOT/'reports/tables/TV6_Final_Tables_Provenance.json')
    for p in [comparison,horizons,seeds]:
        if sha(p)!=provenance['output_hashes'][p.name]:raise ValueError('Report table changed')
    c=pd.read_csv(comparison,float_precision='round_trip');h=pd.read_csv(horizons,float_precision='round_trip');seed=pd.read_csv(seeds,float_precision='round_trip')
    originals=c[c.phase=='original_locked_test'];residual=c[c.phase=='post_development_old_test']
    fig,ax=plt.subplots(figsize=(10.5,3.8))
    for label,start,end,color in [('Train','2015-01-01','2022-12-31','#697f9c'),('Validation','2023-01-01','2023-12-31','#d99b2b'),('Test','2024-01-01','2025-12-31','#2875b9')]:
        g=data[data.date.between(start,end)];ax.plot(g.date,g.adjusted_close,label=label,color=color,lw=1)
    for day in ['2023-01-01','2024-01-01']:ax.axvline(pd.Timestamp(day),ls='--',lw=.8,color='#8b95a3')
    ax.set(xlabel='Session date',ylabel='Adjusted close (USD)',title='AAPL frozen snapshot: time splits by target date');ax.grid(alpha=.18);ax.legend(frameon=False)
    save(fig,'01_data_split.png')
    fig,ax=plt.subplots(figsize=(11,4.1));ax.set(xlim=(0,11),ylim=(0,3.9));ax.axis('off')
    rows=[(2.5,['Raw snapshot','Validation','Scaler / windows','Train / validation','Checkpoints / metrics']),(.7,['Locked release','API request','Input-only inference','Actual comparison','Forecast Lab UI'])]
    for y,labels in rows:
        for i,label in enumerate(labels):
            x=.15+i*2.2;ax.add_patch(FancyBboxPatch((x,y),1.9,.7,boxstyle='round,pad=.05',facecolor='#edf3fb' if y>1 else '#e5f4ef',edgecolor='#6b85a5'))
            ax.text(x+.95,y+.35,label,ha='center',va='center',fontsize=9)
            if i<4:ax.annotate('',xy=(x+2.12,y+.35),xytext=(x+1.95,y+.35),arrowprops=dict(arrowstyle='->',color='#647994'))
    ax.text(.15,3.5,'RESEARCH: train targets remain separate from inference input',fontsize=10,weight='bold')
    ax.text(.15,1.75,'SERVING: fixed weights/scalers; actual joined only after prediction',fontsize=10,weight='bold')
    save(fig,'02_pipeline.png')
    training=[]
    for folder,label in [('tv4_item8_20261125T122649342552Z','LSTM H1 original'),('tv4_item9_20261125T140320407544Z','LSTM H5 original')]:
        summary=read(ROOT/'logs/audit'/folder/'summary.json')
        r=next(r for r in summary['results'] if r['seed']==42 and r.get('lookback')==30)
        path=ROOT/'logs/audit'/folder/'runs'/r['run_id']/'epoch_logs.csv'
        training.append((path,label,r['best_epoch']))
    training.append((ROOT/'logs/audit/tv5_item8_20261126T044554616259Z/history_seed42.csv','CNN H1 original',32))
    fig,axes=plt.subplots(1,3,figsize=(12,3.8))
    for ax,(p,label,best) in zip(axes,training):
        f=pd.read_csv(p,float_precision='round_trip');ax.plot(f.epoch,f.train_loss,label='Train',lw=1.2);ax.plot(f.epoch,f.val_loss,label='Validation',lw=1.2)
        ax.axvline(best,color='#d49631',ls='--',label=f'Best epoch {best}');ax.set(title=label+' / seed 42',xlabel='Epoch',ylabel='MSE scaled (log scale)',yscale='log');ax.grid(alpha=.18);ax.legend(fontsize=7,frameon=False)
    fig.tight_layout();save(fig,'03_training_curves.png')
    fig,axes=plt.subplots(1,2,figsize=(10,3.8));order=['persistence','lstm','cnn'];labels=['Persistence','LSTM','CNN'];colors=['#c48d22','#2469b0','#24917f']
    for ax,metric,std in zip(axes,['mae','rmse'],['mae_std','rmse_std']):
        g=originals[originals.horizon==1].set_index('method').loc[order]
        bars=ax.bar(labels,g[metric],yerr=g[std].fillna(0),color=colors,capsize=4,width=.58)
        for bar,value in zip(bars,g[metric]):ax.text(bar.get_x()+bar.get_width()/2,value+.4,f'{value:.3f}',ha='center',fontsize=9)
        ax.set(title=metric.upper()+' / original locked test',ylabel='USD',ylim=(0,float((g[metric]+g[std].fillna(0)).max())*1.2));ax.grid(axis='y',alpha=.15)
    fig.tight_layout();save(fig,'04_original_h1.png')
    fig,axes=plt.subplots(1,2,figsize=(11,4),sharey=True)
    for ax,phase,method,title in zip(axes,['original_locked_test','post_development_old_test'],['lstm','lstm_residual'],['Original locked test','Residual: old test after development']):
        for m,label,color in [(method,'LSTM','#276aaf'),('persistence','Persistence','#c08e2d')]:
            g=h[(h.phase==phase)&(h.horizon==5)&(h.method==m)&(h.scope=='per_horizon')].sort_values('step')
            ax.plot(g.step,g.rmse,'o-',label=label,color=color)
        ax.set(title=title,xlabel='Horizon (sessions)',xticks=[1,2,3,4,5],ylim=(0,21));ax.grid(alpha=.2);ax.legend(frameon=False)
    axes[0].set_ylabel('RMSE (USD)');fig.tight_layout();save(fig,'05_h5_phases.png')
    ui_path=ROOT/read(ROOT/'logs/audit/tv6_item9_latest.json')['evidence'];ui=read(ui_path)
    if not ui['passed'] or not ui['real_api']:raise ValueError('UI screenshot not accepted')
    screenshot=ui_path.parent/'forecast_h1_desktop.png';shutil.copyfile(screenshot,OUT/'06_forecast_lab.png')
    def metric_cell(row,key):return num(row[key])+((' ± '+num(row[key+'_std'])) if not pd.isna(row[key+'_std']) else '')
    names={'lstm':'LSTM gốc','cnn':'CNN gốc','lstm_residual':'LSTM residual','persistence':'Persistence'}
    tables={}
    series=data.adjusted_close
    tables['DATA_STATS']=md_table(['Chỉ số','Giá trị'],[['Số phiên','2.766'],['Giá nhỏ nhất (USD)',num(series.min())],['Giá lớn nhất (USD)',num(series.max())],['Giá trung bình (USD)',num(series.mean())],['Median (USD)',num(series.median())],['Std mẫu của giá (USD)',num(series.std(ddof=1))]])
    tables['ORIGINAL_H1']=md_table(['Phương pháp','Mẫu','MAE mean ± std (USD)','RMSE mean ± std (USD)'],[[names[m],502,metric_cell(row,'mae'),metric_cell(row,'rmse')] for m in order for _,row in originals[(originals.horizon==1)&(originals.method==m)].iterrows()])
    tables['ORIGINAL_H5']=md_table(['Bước','LSTM MAE','Persistence MAE','LSTM RMSE','Persistence RMSE'],[[str(step) if step else 'Overall']+[num(h[(h.phase=='original_locked_test')&(h.horizon==5)&(h.method==m)&((h.step==step) if step else (h.scope=='overall'))].iloc[0][key]) for key,m in [('mae','lstm'),('mae','persistence'),('rmse','lstm'),('rmse','persistence')]] for step in [1,2,3,4,5,0]])
    tables['RESIDUAL']=md_table(['H','Phương pháp','Mẫu','MAE mean ± std (USD)','RMSE mean ± std (USD)'],[[int(row.horizon),names[row.method],int(row.samples),metric_cell(row,'mae'),metric_cell(row,'rmse')] for _,row in residual.iterrows()])
    gains=[]
    for mode in [1,5]:
        r=residual[(residual.horizon==mode)&(residual.method=='lstm_residual')].iloc[0];b=residual[(residual.horizon==mode)&(residual.method=='persistence')].iloc[0]
        gains.append(f"Ở H{mode}, MAE giảm {num(b.mae-r.mae)} USD, tương đương {num(100*(b.mae-r.mae)/b.mae,3)}%; RMSE giảm {num(b.rmse-r.rmse)} USD, tương đương {num(100*(b.rmse-r.rmse)/b.rmse,3)}% so với persistence.")
    tables['GAIN_TEXT']='\n\n'.join(gains)
    selected=seed[(seed.forecast_length==1)|(seed.metric_scope=='overall')]
    tables['PER_SEED']=md_table(['Giai đoạn','Mô hình','H','Seed','MAE USD','RMSE USD'],[[('Gốc' if row.evaluation_phase=='original_locked_test' else 'Sau phát triển/test cũ'),names[row.method],int(row.forecast_length),('—' if pd.isna(row.seed) else int(row.seed)),num(row.mae_usd),num(row.rmse_usd)] for row in selected.itertuples()])
    text=REPORT.read_text(encoding='utf-8')
    for key,body in tables.items():
        pattern=rf'(?<=<!-- BEGIN:AUTO:{key} -->).*?(?=<!-- END:AUTO:{key} -->)'
        text,count=re.subn(pattern,'\n'+body+'\n',text,flags=re.S)
        if count!=1:raise ValueError('Missing/duplicate table marker '+key)
    # Editorial spacing, leaving code/identifiers intact.
    pieces=re.split(r'(```.*?```|`[^`\n]+`|https?://\S+)',text,flags=re.S)
    for i in range(0,len(pieces),2):
        p=pieces[i]
        def space_word(match):
            word=match.group(0)
            if re.fullmatch(r'(?:float|Float|H|h|TV|Conv|MaxPool|v)\d+d?|1D',word):return word
            return re.sub(r'(?<=[^\W\d_])(?=\d)|(?<=\d)(?=[^\W\d_])',' ',word)
        p=re.sub(r'\b[^\W_]+\b',space_word,p)
        p=re.sub(r',(?=[A-Za-zÀ-ỹ])',', ',p)
        p=p.replace('42,123,456','42, 123, 456').replace('CPUfloat64','CPU float64').replace('Windows64-bit','Windows 64-bit').replace('1 D','1D')
        pieces[i]=p
    REPORT.write_text(''.join(pieces),encoding='utf-8')
    inputs=[snapshot,comparison,horizons,seeds,ui_path,screenshot,*[p for p,_,_ in training]]
    receipt=dict(passed=True,training=False,inputs={p.relative_to(ROOT).as_posix():sha(p) for p in inputs},
        figure_hashes={p.name:sha(p) for p in OUT.glob('*.png')},main_report_sha256=sha(REPORT))
    folder=ROOT/'logs/audit/tv6_report_20261128';folder.mkdir(exist_ok=True)
    (folder/'assets.json').write_text(json.dumps(receipt,indent=2))
    print(json.dumps(dict(passed=True,figures=len(receipt['figure_hashes']),tables=len(tables),training=False)))


if __name__=='__main__':main()
