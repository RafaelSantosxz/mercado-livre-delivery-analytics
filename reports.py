"""Generate local, aggregate-only Excel and PDF from validated tables."""
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak
from reportlab.lib.pagesizes import A4
NAVY='#112C46'; BLUE='#176B87'; TEAL='#159A9C'; GOLD='#F9BE45'; GRAY='#5E6D7B'
def num(x):return f'{int(x):,}'.replace(',','.')
def pct(x):return 'n/d' if pd.isna(x) else f'{x:.1f}%'.replace('.',',')
SHORT={'Não entrega / demora na entrega do produto':'Não entrega / demora',
       'Produto entregue incompleto / diferente do pedido':'Incompleto / diferente',
       'Produto entregue incompleto / diferente do pedido / danificado':'Incompleto / diferente / danificado',
       'Demora na montagem / montagem incorreta / incompleta':'Montagem'}
def short(v):return SHORT.get(v,v)
def chart(t,p):
    d=t['prioridades']; m=t['por_mes']
    fig, ax=plt.subplots(1,2,figsize=(11,4.5),gridspec_kw={'width_ratios':[1.5,1]})
    y=np.arange(len(d))
    bars=ax[0].barh(y,d.nao_resolvidas,color=[BLUE]+[TEAL]*(len(d)-1))
    ax[0].set_yticks(y,[short(x) for x in d.motivo],fontsize=9);ax[0].invert_yaxis()
    ax[0].bar_label(bars,padding=4);ax[0].set_xlim(0,max(d.nao_resolvidas.max()*1.17,1))
    ax[0].set_title('Motivos: casos não resolvidos',loc='left',fontweight='bold',color=NAVY)
    ax[1].bar(m.mes,m.resolvidas,label='Resolvidas',color=TEAL)
    ax[1].bar(m.mes,m.nao_resolvidas,bottom=m.resolvidas,label='Não resolvidas',color=BLUE)
    ax[1].bar(m.mes,m.sem_avaliacao,bottom=m.resolvidas+m.nao_resolvidas,label='Sem avaliação',color='#BFCAD0')
    ax[1].set_title('Finalizadas por mês',loc='left',fontweight='bold',color=NAVY);ax[1].legend(frameon=False,fontsize=8)
    for a in ax:a.spines[['top','right','left']].set_visible(False);a.grid(axis='x' if a==ax[0] else 'y',alpha=.15);a.set_axisbelow(True)
    fig.tight_layout();fig.savefig(p/'dashboard.png',dpi=180,bbox_inches='tight');plt.close(fig)
    fig,ax=plt.subplots(figsize=(9,4));x=np.arange(len(d));b=ax.bar(x,d.nao_resolvidas,color=BLUE);ax.bar_label(b,padding=3)
    ax.set_xticks(x,[short(v) for v in d.motivo],rotation=15,ha='right',fontsize=9);ax.set_ylabel('Não resolvidas');ax2=ax.twinx()
    ax2.plot(x,d.pareto_acumulado_pct,color='#D28910',marker='o');ax2.axhline(80,ls='--',color=GRAY,alpha=.5);ax2.set_ylim(0,110);ax2.set_ylabel('Parcela acumulada (%)')
    ax.set_title('Pareto de reclamações não resolvidas',loc='left',fontweight='bold',color=NAVY);fig.tight_layout()
    fig.savefig(p/'pareto.png',dpi=160,bbox_inches='tight');plt.close(fig)
def excel(t,p):
    sheets={'prioridades':'Prioridades','por_mes':'Meses','por_uf':'UF','motivo_mes':'Motivo_mes',
            'metricas_motivo_mes':'Prazos_notas','metricas_totais':'Prazos_por_mes','historico_sp':'Procon_SP',
            'fato_entrega':'Fato_entrega','distribuicao':'Distribuicao','revisar_rotulos':'Auditoria_rotulos'}
    with pd.ExcelWriter(p/'Projeto_02_Analise.xlsx',engine='xlsxwriter') as w:
        bk=w.book; dash=bk.add_worksheet('Resumo'); w.sheets['Resumo']=dash
        title=bk.add_format({'font_size':23,'bold':True,'font_color':'white','bg_color':NAVY})
        sub=bk.add_format({'font_size':11,'font_color':GRAY,'text_wrap':True,'valign':'vcenter'})
        kpi_label=bk.add_format({'font_size':11,'bold':True,'font_color':'white','bg_color':BLUE,'align':'center','valign':'vcenter'})
        kpi=bk.add_format({'font_size':21,'bold':True,'font_color':NAVY,'bg_color':'#E7F1F4','align':'center','num_format':'#,##0','valign':'vcenter'})
        kpi_pct=bk.add_format({'font_size':21,'bold':True,'font_color':NAVY,'bg_color':'#E7F1F4','align':'center','num_format':'0.0%','valign':'vcenter'})
        dash.set_tab_color(BLUE);dash.set_column('A:L',12);dash.set_row(0,34);dash.merge_range('A1:L1','MERCADO LIVRE | EXPERIÊNCIA DE ENTREGA',title)
        m=t['por_mes']; periodo=' a '.join([m.mes.min(),m.mes.max()])
        dash.merge_range('A2:L3',f'Consumidor.gov.br • finalizações {periodo} • estudo independente • apenas Grupo Problema = Entrega do Produto. Não é taxa por pedido.',sub)
        for a,b,label,v,fmt in [('A','C','Casos finalizados',m.casos.sum(),kpi),('D','F','Não resolvidas',m.nao_resolvidas.sum(),kpi),
        ('G','I','Não resolvidas / avaliadas',m.nao_resolvidas.sum()/m.avaliadas.sum() if m.avaliadas.sum() else None,kpi_pct),
        ('J','L','Cobertura avaliação',m.avaliadas.sum()/m.casos.sum(),kpi_pct)]:
            dash.merge_range(f'{a}4:{b}4',label,kpi_label);dash.merge_range(f'{a}5:{b}6',v,fmt)
        dash.merge_range('A8:L9','A taxa entre avaliadas exclui sem avaliação; o índice oficial de solução as inclui como resolvidas. Use as contagens para recalcular taxas; não faça média de percentuais.',sub)
        fmt=bk.add_format({'num_format':'0.00'});hdr=bk.add_format({'bold':True,'font_color':'white','bg_color':NAVY,'text_wrap':True})
        for name,sheet in sheets.items():
            d=t[name];d.to_excel(w,sheet_name=sheet,index=False)
            ws=w.sheets[sheet];ws.freeze_panes(1,0);ws.autofilter(0,0,len(d),len(d.columns)-1);ws.set_row(0,30,hdr)
            for j,col in enumerate(d.columns):
                ws.write(0,j,col,hdr);wid=min(65,max(15,len(col)+3, int(d[col].astype(str).str.len().quantile(.95))+2 if len(d) else 15))
                ws.set_column(j,j,wid,fmt if pd.api.types.is_float_dtype(d[col]) else None)
        d=t['prioridades'];c=bk.add_chart({'type':'bar'})
        # Short labels for dashboard separate from raw data
        for i,r in enumerate(d.itertuples(),start=33):
            dash.write(i,0,short(r.motivo));dash.write(i,1,int(r.nao_resolvidas));dash.write(i,2,float(r.pareto_acumulado_pct))
        c.add_series({'name':'Não resolvidas','categories':['Resumo',33,0,32+len(d),0],'values':['Resumo',33,1,32+len(d),1],'fill':{'color':BLUE},'data_labels':{'value':True}})
        c.set_title({'name':'Prioridade por motivo'});c.set_y_axis({'reverse':True});c.set_legend({'none':True});c.set_size({'width':510,'height':330});dash.insert_chart('A11',c)
        mm=t['por_mes'];c=bk.add_chart({'type':'column','subtype':'stacked'})
        for col,color,label in [('resolvidas',TEAL,'Resolvidas'),('nao_resolvidas',BLUE,'Não resolvidas'),('sem_avaliacao','#C6D2D7','Sem avaliação')]:
            j=mm.columns.get_loc(col);c.add_series({'name':label,'categories':['Meses',1,0,len(mm),0],'values':['Meses',1,j,len(mm),j],'fill':{'color':color}})
        c.set_title({'name':'Reclamações finalizadas por mês'});c.set_legend({'position':'bottom'});c.set_size({'width':490,'height':330});dash.insert_chart('G11',c)
        dash.hide_gridlines(2)
def pdf(t,p):
    styles=getSampleStyleSheet();styles.add(ParagraphStyle(name='Hero',fontName='Helvetica-Bold',fontSize=27,leading=31,textColor=colors.HexColor(NAVY),spaceAfter=10))
    styles.add(ParagraphStyle(name='Subtitle',fontName='Helvetica',fontSize=11,leading=15,textColor=colors.HexColor(GRAY),spaceAfter=12))
    styles.add(ParagraphStyle(name='HeadingX',fontName='Helvetica-Bold',fontSize=15,leading=20,textColor=colors.HexColor(NAVY),spaceBefore=9,spaceAfter=6))
    styles.add(ParagraphStyle(name='BodyX',fontName='Helvetica',fontSize=10,leading=14,spaceAfter=7,textColor=colors.HexColor(NAVY)))
    styles.add(ParagraphStyle(name='SmallX',fontName='Helvetica',fontSize=8,leading=11,spaceAfter=5,textColor=colors.HexColor(GRAY)))
    styles.add(ParagraphStyle(name='KPI',fontName='Helvetica-Bold',fontSize=20,leading=23,textColor=colors.HexColor(NAVY),alignment=TA_CENTER))
    styles.add(ParagraphStyle(name='KLabel',fontName='Helvetica',fontSize=9,leading=12,textColor=colors.HexColor(NAVY),alignment=TA_CENTER))
    H=lambda x:Paragraph(x,styles['HeadingX'])
    P=lambda x:Paragraph(x,styles['BodyX'])
    S=lambda x:Paragraph(x,styles['SmallX'])
    m=t['por_mes'];d=t['prioridades'];r=d.iloc[0]; second=d.iloc[1] if len(d)>1 else r
    total=m.casos.sum();nao=m.nao_resolvidas.sum();av=m.avaliadas.sum(); cov=av/total*100
    ranking=t['motivo_mes'];top=ranking[ranking.ranking_volume.eq(1)]
    stable=top.motivo.nunique()==1 and top.mes.nunique()==len(m)
    ranks='; '.join(f"{i.mes}: {short(i.motivo)} ({num(i.nao_resolvidas)} casos)" for i in top.itertuples())
    def table(data,widths):
        tab=Table(data,colWidths=widths,repeatRows=1)
        tab.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor(NAVY)),('TEXTCOLOR',(0,0),(-1,0),colors.white),
          ('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),('FONTNAME',(0,1),(-1,-1),'Helvetica'),('FONTSIZE',(0,0),(-1,-1),8),
          ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.HexColor('#EAF2F4'),colors.white]),('VALIGN',(0,0),(-1,-1),'MIDDLE'),
          ('BOTTOMPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),7)]));return tab
    story=[Paragraph('Projeto 02 | Mercado Livre',styles['Hero']),Paragraph('RECLAMAÇÕES DE ENTREGA • ESTUDO DE CASO INDEPENDENTE • RAFAEL SANTOS',styles['Subtitle']),
           P(f'<b>Pergunta:</b> quais motivos de entrega concentram mais avaliações não resolvidas e qual ação merece um teste piloto? Dados finalizados de {m.mes.min()} a {m.mes.max()}, Consumidor.gov.br.')]
    labels=['Casos finalizados','Não resolvidas','Não resolvidas / avaliadas','Cobertura de avaliação']
    vals=[num(total),num(nao),pct(100*nao/av) if av else 'n/d',pct(cov)]
    k=Table([[Paragraph(x,styles['KLabel']) for x in labels],[Paragraph(x,styles['KPI']) for x in vals]],colWidths=[4.25*cm]*4)
    k.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),colors.HexColor('#E7F1F4')),('BOTTOMPADDING',(0,0),(-1,-1),8),('TOPPADDING',(0,0),(-1,-1),8)]));story+=[k,Spacer(1,8)]
    story += [H('Decisão recomendada'),P(f"<b>{r.motivo}</b> concentra {num(r.nao_resolvidas)} avaliações não resolvidas ({pct(r.parcela_nao_resolvidas_pct)} do total não resolvido). A taxa entre avaliadas desse motivo é {pct(r.taxa_nao_resolvidas_pct)} (n={num(r.avaliadas)} avaliadas)."),
       P(f"Estabilidade no recorte: {ranks}. {'A prioridade por volume se manteve nos dois meses.' if stable else 'O líder por volume não foi constante.'} Dois meses não garantem generalização."),
       Image(str(p/'dashboard.png'),width=17.1*cm,height=7.0*cm),
       H('O que estes números não dizem'),P('Reclamações finalizadas não são pedidos, entregas nem reclamações abertas no mês. A escolha de usar a plataforma e a falta de avaliação introduzem viés. Não inferimos causas, desempenho por transportadora ou impactos financeiros sem denominadores internos. O índice oficial inclui as não avaliadas como resolvidas; a taxa deste estudo exclui-as.')]
    story += [PageBreak(),Paragraph('Diagnóstico | evidências e limites',styles['Hero']),
       H('Motivos e Pareto'),table([['Motivo','Casos','Não resolv.','Avaliadas','Taxa*','Cobert.']]+[[short(i.motivo),num(i.casos),num(i.nao_resolvidas),num(i.avaliadas),pct(i.taxa_nao_resolvidas_pct),pct(i.cobertura_avaliacao_pct)] for i in d.itertuples()],[6.1*cm,1.8*cm,2.3*cm,1.9*cm,2.0*cm,2.1*cm]),
       S('* Não resolvidas / avaliadas. Menos de 30 avaliações = amostra pequena (exploratória). Sem avaliações = taxa indefinida.'),
       Image(str(p/'pareto.png'),width=16.9*cm,height=7.5*cm),H('Prazos, satisfação e UF')]
    topuf=t['por_uf'].head(3)
    story.append(P('Maior volume não resolvido por UF: '+', '.join(f'{i.uf} ({num(i.nao_resolvidas)})' for i in topuf.itertuples())+'. Não é ranking de risco por pedido.'))
    md=t['metricas_totais']
    story += [table([['Mês','Prazo n','Mediana (dias)','Q1–Q3','Nota n','Mediana nota']]+[[i.mes,num(i.dias_resposta_n),f'{i.dias_resposta_mediana:g}',f'{i.dias_resposta_q1:g} – {i.dias_resposta_q3:g}',num(i.nota_n),f'{i.nota_mediana:g}'] for i in md.itertuples()],[2.4*cm,2.5*cm,3.0*cm,2.8*cm,2.5*cm,3*cm]),
       S('Prazo em dias, satisfação de 1 a 5. Valores ausentes excluídos da distribuição; as tabelas detalhadas contêm n, ausentes, média, quartis e desvio-padrão. Nenhuma associação é interpretada como causa.')]
    story += [PageBreak(),Paragraph('Plano de ação | piloto controlado',styles['Hero']),
       H('Hipótese a testar'),P('Se o primeiro motivo for atraso/não entrega, testar aviso proativo com nova previsão de entrega, rastreio claro e caminho de resolução antes do cliente procurar atendimento. A categoria não distingue atraso de não entrega; use eventos internos para segmentar.'),
       H('Desenho de teste proposto'),P('<b>Elegíveis:</b> pedidos com desvio confirmado da data prometida e sem cancelamento anterior ao sorteio. Randomizar por cliente (ou cluster operacional se houver contaminação) entre tratamento e atendimento usual; estratificar por UF, transportadora e faixa de atraso. Não atrasar assistência do grupo controle.'),
       P('<b>Indicador principal:</b> proporção de pedidos elegíveis com contato/reclamação de entrega não resolvida após janela fixa de acompanhamento, definida antes do teste (ex.: 30 dias). Comparar grupos por intenção de tratar, com diferença em pontos percentuais e intervalo de confiança de 95%.'),
       P('<b>Guardrails:</b> satisfação, cancelamento, reembolso, contatos repetidos, custo de atendimento e tempo de solução. Determinar amostra e duração com taxa-base interna e efeito mínimo relevante; não declarar ganho antes dos resultados.'),
       H('Gatilho de monitoramento'),P('Priorizar motivo por volume de não resolvidas (desempate por volume total), verificar cobertura de avaliação e estabilidade em mês posterior. Alerta exploratório: ≥30 avaliadas, cobertura ≥40%, taxa ≥40% e ≥20 não resolvidas no mês. São parâmetros propostos, não limiares oficiais; reavaliar após calibração.'),
       H('Dados internos necessários'),P('ID pseudonimizado de pedido/cliente, data prometida e real, status e eventos do rastreio, transportadora, UF, cancelamento/reembolso, registros de contato, desfecho, distribuição de tratamento, custo e satisfação. Sem acesso a esses dados, o piloto não foi executado.'),
       H('Histórico separado: Procon-SP'),P('Reclamações fundamentadas (todos os motivos/segunda fase): 6.049 (2024) e 5.026 (2025), variação de -16,91%; atendidas 30,5% e 31,2%, +0,7 p.p. Cobertura de 71 para 126 Procons municipais. Não combine denominadores com Consumidor.gov.br.'),
       S('Fontes: dados abertos Consumidor.gov.br • https://www.consumidor.gov.br/pages/dadosabertos/externo/ • FAQ indicadores • https://www.consumidor.gov.br/pages/conteudo/publico/1 • Procon-SP Cadastro 2024 e 2025 (links e hashes em FONTES.md/manifesto). Acesso em 28/12/2026.')]
    def footer(canvas,doc):
        canvas.setStrokeColor(colors.HexColor(TEAL));canvas.setLineWidth(1);canvas.line(2*cm,1.25*cm,19*cm,1.25*cm)
        canvas.setFont('Helvetica',8);canvas.setFillColor(colors.HexColor(GRAY));canvas.drawString(2*cm,.85*cm,'RAFAEL SANTOS · PORTFÓLIO / ANÁLISE DE DADOS · ESTUDO INDEPENDENTE')
        canvas.drawRightString(19*cm,.85*cm,str(doc.page))
    doc=SimpleDocTemplate(str(p/'Relatorio_Executivo_Projeto_02.pdf'),pagesize=A4,rightMargin=1.9*cm,leftMargin=1.9*cm,topMargin=1.5*cm,bottomMargin=1.7*cm)
    doc.build(story,onFirstPage=footer,onLaterPages=footer)
def generate(t,p):
    chart(t,p);excel(t,p);pdf(t,p)
