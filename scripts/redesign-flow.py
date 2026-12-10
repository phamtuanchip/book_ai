#!/usr/bin/env python3
"""Render the book's editorial flowcharts as dependency-free inline SVG."""
from pathlib import Path
from html import escape as esc
import re, sys

ROOT=Path(__file__).resolve().parents[1]
W=880
class Diagram:
    def __init__(self, key, h):
        self.key,self.h=key,h
        self.back=[]; self.edges=[]; self.nodes=[]; self.labels=[]
    def panel(self,x,y,w,h,title):
        self.back.append(f'<rect class="fd-panel" x="{x}" y="{y}" width="{w}" height="{h}" rx="17"/>')
        self.label(x+20,y+29,title,'eyebrow',False)
    def label(self,x,y,value,kind='note',center=True):
        self.labels.append(f'<text class="fd-{kind}" x="{x}" y="{y}" text-anchor="{"middle" if center else "start"}">{esc(value)}</text>')
    def card(self,x,y,w,h,copy,tone='core'):
        tx=x+w/2
        title,*body=copy.split('|')
        ty=y+h/2+5-10*len(body)
        t=f'<g class="fd-card fd-{tone}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12"/><text class="fd-title" x="{tx:g}" y="{ty:g}">{esc(title)}</text>'
        for i,line in enumerate(body,1):
            t+=f'<text class="fd-sub" x="{tx:g}" y="{ty+20*i:g}">{esc(line)}</text>'
        self.nodes.append(t+'</g>')
        return ((x,y+h/2),(x+w,y+h/2),(tx,y),(tx,y+h))
    def edge(self,*points,tone='core',kind='route',curve=None,marker=True):
        d=curve or 'M'+' L'.join(f'{x:g} {y:g}' for x,y in points)
        n=len(self.edges)
        key=f'fd-{self.key}-{tone}'
        mark=f' marker-end="url(#{key})"' if marker else ''
        self.edges.append(f'<g class="fd-edge fd-{tone} fd-{kind}"><path class="fd-line" d="{d}"{mark}/><path class="flow-spark" d="{d}" aria-hidden="true" style="--delay:{-(n%7)*.12:.2f}s"/></g>')
    def svg(self,attrs):
        markers=''.join(f'<marker id="fd-{self.key}-{k}" class="fd-head fd-{k}" viewBox="0 0 8 8" refX="8" refY="4" markerWidth="8" markerHeight="8" markerUnits="userSpaceOnUse" orient="auto"><path d="M0 0 L8 4 L0 8 L2 4 Z"/></marker>' for k in ('core','data','human','warn','neutral'))
        return f'<svg class="fd" viewBox="0 0 {W} {self.h}" {attrs}>\n<defs>{markers}</defs>\n'+'\n'.join(self.back+self.edges+self.nodes+self.labels)+'\n</svg>'

def row(d,items,y=26,h=72,margin=30,gap=32,x2=None,reverse=False,links=True):
    upper=W-margin if x2 is None else x2
    w=(upper-margin-(len(items)-1)*gap)/len(items)
    starts=[margin+i*(w+gap) for i in range(len(items))]
    if reverse:starts.reverse()
    nodes=[d.card(x,y,w,h,v if isinstance(v,str) else v[0],'core' if isinstance(v,str) and i else 'neutral' if isinstance(v,str) else v[1]) for i,(x,v) in enumerate(zip(starts,items))]
    if links:
        for a,b in zip(nodes,nodes[1:]):d.edge(a[0 if reverse else 1],b[1 if reverse else 0])
    return nodes

def vertical(d,items,y=24,x=200,w=480,h=58,gap=32):
    a=[d.card(x,y+i*(h+gap),w,h,v if isinstance(v,str) else v[0],'core' if isinstance(v,str) and i else 'neutral' if isinstance(v,str) else v[1]) for i,v in enumerate(items)]
    for i,j in zip(a,a[1:]):d.edge(i[3],j[2])
    return a

def fork(d,start,ends,mid,tones=None,labels=None):
    for i,end in enumerate(ends):
        x,y=end; sx,sy=start
        tone=tones[i] if tones else 'core'
        distance=abs(x-sx); bend=min(12,distance/3)
        if bend<1:
            d.edge(start,end,tone=tone)
        else:
            k=1 if x>sx else -1
            d.edge(tone=tone,curve=f'M{sx:g} {sy:g} V{mid-bend:g} Q{sx:g} {mid:g} {sx+k*bend:g} {mid:g} H{x-k*bend:g} Q{x:g} {mid:g} {x:g} {mid+bend:g} V{y:g}')
        if labels:d.label(x+35,mid+26,labels[i],'branch')

def cycle(d,v,y=26,feedback='Quay lại bước đầu',end_y=155):
    a=row(d,v,y)
    x1,y1=a[-1][3]; x2,y2=a[0][3]
    d.edge(tone='neutral',kind='feedback',curve=f'M{x1:g} {y1:g} V{end_y-14:g} Q{x1:g} {end_y:g} {x1-14:g} {end_y:g} H{x2+14:g} Q{x2:g} {end_y:g} {x2:g} {end_y-14:g} V{y2:g}')
    d.label((x1+x2)/2,end_y+25,feedback)
    return a

def diagram(code,i):
    k=f'{code}-{i}'
    if code=='02':
        d=Diagram(k,186 if i==0 else 150)
        if i==0:cycle(d,['“Hôm nay trời rất',('Mô hình','core'),('“đẹp”','data')],feedback='Ghép token vào đầu vào và dự đoán tiếp',end_y=144)
        else:row(d,['1. Pretraining|Học ngôn ngữ và kiến thức|từ kho văn bản lớn','2. Fine-tuning|Học làm theo hướng dẫn|qua ví dụ của con người',('3. RLHF / Alignment|Tinh chỉnh qua phản hồi|để hữu ích và an toàn','human')],y=32,h=86)
    elif code=='03':
        d=Diagram(k,470)
        _,gate=vertical(d,['Bắt đầu chọn mô hình',('Bắt buộc tự host?|Bảo mật / tuân thủ','human')],x=275,w=330)
        left=d.card(55,230,270,66,'Mô hình mở (open-weight)|Tự host','data')
        right=d.card(495,230,330,66,'Cần reasoning sâu?|Độ chính xác cao','human')
        fork(d,gate[3],[left[2],right[2]],195,['data','core'],['Có','Không'])
        yes=d.card(410,365,205,70,'Mô hình đóng|Ưu tiên bản mạnh','data')
        no=d.card(645,365,205,70,'Mô hình đóng|Bản nhỏ, nhanh, rẻ','core')
        fork(d,right[3],[yes[2],no[2]],329,['data','core'],['Có','Không'])
    elif code in ('05','06','09','10'):
        d=Diagram(k,188)
        v,f={
            '05':(['Viết prompt','Xem đầu ra','Chỉ ra chỗ sai / thiếu',('Tinh chỉnh','data')],'Lặp lại với prompt đã chỉnh'),
            '06':(['Draft|Viết bản nháp','Critique|Tự phê bình',('Refine|Chỉnh lại','data')],'Lặp 1–2 vòng; dừng khi không còn cải thiện'),
            '09':(['Giao việc rõ','Agent đọc / sửa|và chạy lệnh',('Bạn review diff','human'),('Chấp nhận|hoặc yêu cầu sửa','data')],'Nếu cần sửa, giao lại với phản hồi cụ thể'),
            '10':(['Code từ AI',('Checklist 6 mục','human'),('Merge|Chỉ khi Pass','data')],'Nếu Fail: quay lại sửa rồi review từ đầu')
        }[code]
        cycle(d,v,feedback=f,end_y=145)
    elif code=='07':
        d=Diagram(k,307)
        hub=d.card(300,24,280,56,'Tình huống của bạn?','neutral')
        a=row(d,['Chưa có code','Code lạ / khó hiểu','Code chạy nhưng lỗi','Code chạy đúng|cần cải thiện'],139,60,links=False)
        b=row(d,[(v,'data') for v in ['Sinh code mới','Giải thích code','Debug','Refactor / Sinh test']],228,54,links=False)
        fork(d,hub[3],[n[2] for n in a],111)
        for s,t in zip(a,b):d.edge(s[3],t[2],tone='data')
    elif code=='11':
        d=Diagram(k,134)
        row(d,['1. Phân rã|Chương 6','2. Ngữ cảnh|Chương 5','3. Thực hiện|Code / suy luận|Chương 6, 7','4. Test|Chương 7',('5. Review|Chương 10','human')])
    elif code=='12':
        d=Diagram(k,198)
        cycle(d,['PLAN|Lập kế hoạch','ACT|Gọi công cụ',('OBSERVE|Đọc kết quả','data')],feedback='Lặp đến khi đạt mục tiêu, hết ngân sách bước hoặc chạm giới hạn quyền.',end_y=151)
    elif code=='13' and i==0:
        d=Diagram(k,284)
        d.panel(18,17,465,245,'01 · ĐIỀU PHỐI SONG SONG')
        d.panel(501,17,361,245,'02 · PIPELINE TUẦN TỰ')
        hub=d.card(131,70,240,56,'Orchestrator','neutral')
        a=row(d,['Sub-agent A','Sub-agent B','Sub-agent C'],175,49,32,14,469,links=False)
        fork(d,hub[3],[n[2] for n in a],151)
        row(d,['Agent 1',('Agent 2','data')],126,56,523,34,840)
        d.label(250,246,'Giao việc, gộp kết quả và chọn bước kế tiếp')
        d.label(680,215,'Xong bước trước mới chuyển bước sau')
    elif code=='13':
        d=Diagram(k,457)
        vertical(d,['1. Câu hỏi người dùng','2. Tìm kiếm ngữ nghĩa|Embedding trong kho tài liệu nội bộ','3. Lấy các đoạn liên quan nhất','4. Đưa tài liệu vào ngữ cảnh|Yêu cầu mô hình dựa trên dữ liệu đã lấy',('5. Mô hình trả lời|Có thể kèm trích dẫn nguồn','data')],y=20,x=200,h=59,gap=28)
    elif code=='14':
        d=Diagram(k,528)
        for x,v in [(85,'Người dùng'),(440,'Agent'),(795,'Tools')]:
            d.card(x-70,18,140,52,v,'neutral')
            d.back.append(f'<path class="fd-lifeline" d="M{x} 71 V477"/>')
        rows=[(85,440,'Kiểm tra đơn #4471, báo khách nếu trễ','core'),(440,795,'get_order_status(4471)','core'),(795,440,'Kết quả: đơn bị trễ','data'),(440,795,'send_notification(…) nếu đơn bị trễ','core'),(795,440,'Kết quả: đã gửi thông báo','data'),(440,85,'Đơn bị trễ, đã gửi email báo khách','data')]
        for y,(a,b,txt,tone) in zip([111,172,234,336,398,459],rows):
            d.edge((a,y),(b,y),tone=tone)
            d.label((a+b)/2,y-12,txt,'clear')
        d.card(228,259,424,48,'Agent lập lại kế hoạch dựa trên kết quả','human')
        d.label(440,510,'Nếu đơn đúng hạn, agent không gọi công cụ gửi thông báo.')
    elif code in ('15','16'):
        d=Diagram(k,297)
        start,gate,yes,no = {
          '15':('Nhận yêu cầu nghỉ phép','Đủ ngày phép và đúng chính sách?','approve_request|Agent tự phê duyệt','notify_manager|Quản lý quyết định'),
          '16':('Agent đề xuất','Hành động rủi ro cao?','Chờ con người phê duyệt','Agent tự thực thi')
        }[code]
        _,n=vertical(d,[start,(gate,'human')],x=260,w=360,h=51,gap=31)
        tones=['human','data'] if code=='16' else ['data','human']
        a=d.card(102,223,280,55,yes,tones[0]);b=d.card(498,223,280,55,no,tones[1])
        fork(d,n[3],[a[2],b[2]],184,tones,['Có','Không'])
    elif code=='17':
        d=Diagram(k,365)
        a=row(d,['01 · Yêu cầu|User story / làm rõ','02 · Thiết kế|Kiến trúc, ADR','03 · Code|Sinh code / refactor','04 · Test|Test case / dữ liệu'],30,74)
        b=row(d,[('05 · Review|Gợi ý sửa / kiểm tra','human'),'06 · Deploy|Release note / pipeline',('07 · Vận hành|Log / incident / bảo trì','data')],177,74,margin=30,gap=32,reverse=True)
        d.edge(a[-1][3],(a[-1][3][0],140),(b[0][2][0],140),b[0][2])
        x,y=b[-1][3]; u,v=a[0][0]
        d.edge(tone='neutral',kind='feedback',curve=f'M{x:g} {y:g} V291 Q{x:g} 305 {x-14:g} 305 H28 Q14 305 14 291 V{v:g} H{u:g}')
        d.label(440,336,'Dữ liệu vận hành quay lại vòng lập kế hoạch tiếp theo.')
    elif code=='18':
        d=Diagram(k,137)
        row(d,['Ý tưởng thô|1–2 câu từ PO','AI đề xuất|User story và câu hỏi',('PO trả lời|Làm rõ yêu cầu','human'),('Sẵn sàng|Chương 19–20','data')])
    elif code=='19':
        d=Diagram(k,432)
        configs=[('A · GỌI API ĐỒNG BỘ',['App','Notify API'],'Đơn giản; App chờ phản hồi.'),
                 ('B · MESSAGE QUEUE',['App','Queue','Notify worker'],'App không chờ; các phần tách rời.'),
                 ('C · EVENT-DRIVEN PUB/SUB',[], 'Nhiều consumer độc lập; khó vận hành hơn.')]
        for idx,(head,items,note) in enumerate(configs):
            y=14+idx*137
            d.panel(16,y,848,124,head)
            d.label(36,y+94,note,center=False)
            if items:row(d,[items[0]]+[(v,'data') for v in items[1:]],y+34,54,margin=366,gap=24,x2=841)
            else:
                a=d.card(366,y+37,106,50,'App','neutral');b=d.card(505,y+37,112,50,'Event bus','data')
                d.edge(a[1],b[0]); c=d.card(690,y+14,150,39,'Notify','core');e=d.card(690,y+72,150,39,'Consumer khác','core')
                for f in (c,e):d.edge(b[1],(645,b[1][1]),(645,f[0][1]),f[0],tone='data')
    elif code=='20':
        d=Diagram(k,139)
        row(d,['Mở PR','AI review|Comment gợi ý','Chạy test|Gợi ý test thiếu',('Merge|Sau khi người duyệt','human'),('Sinh release note','data')])
    elif code=='21':
        d=Diagram(k,307)
        a=d.card(25,117,134,66,'Alert kích hoạt','warn')
        mid=[d.card(234,24+99*i,180,56,v,'data') for i,v in enumerate(['Tra log gần đây','Tra lịch sử deploy','Tra runbook'])]
        b=d.card(492,117,157,66,'Tóm tắt báo cáo|cho on-call','core')
        c=d.card(707,117,151,66,'Người trực|quyết định xử lý','human')
        for i,n in enumerate(mid):
            p=n[0];q=n[1]; sy=138+i*12
            d.edge((159,sy),(190,sy),(190,p[1]),p,tone='data')
            d.edge(q,(458,q[1]),(458,sy),(492,sy),tone='data')
        d.edge(b[1],c[0],tone='human')
    elif code=='22':
        d=Diagram(k,509)
        hub=d.card(310,23,260,57,'Orchestrator','core')
        d.label(31,112,'ĐIỀU PHỐI AGENT','eyebrow',False)
        a=row(d,['Planner|Ch. 18','Coder|Ch. 20','Reviewer|Ch. 20','Tester|Ch. 20','Deploy / Ops|Ch. 21'],154,66,links=False)
        for i,n in enumerate(a):
            x,y=n[2]; sx=348+i*46
            d.edge(curve=f'M{sx:g} 80 C{sx:g} 116 {x:g} 111 {x:g} {y:g}')
        for i,j in zip(a,a[1:]):d.edge(i[1],j[0],tone='neutral')
        knowledge=d.card(202,291,476,64,'Knowledge Base dùng chung|Codebase (RAG), ADR, runbook, quy ước, incident','data')
        for i,n in enumerate(a):
            x,y=n[3]; xt=230+105*i
            d.edge(curve=f'M{x:g} {y:g} C{x:g} 254 {xt:g} 257 {xt:g} 291',tone='data',kind='reference',marker=False)
        g1=d.card(30,383,320,59,'Người duyệt kế hoạch|Sau Planner','human')
        g2=d.card(530,383,320,59,'Người duyệt triển khai|Trước Deploy / Ops','human')
        d.edge((51,220),(51,383),tone='human')
        d.edge((830,383),(830,220),tone='human')
        d.card(140,462,600,37,'Audit Log & Giám sát · Ghi hành động của tất cả agent','neutral')
    elif code=='23':
        d=Diagram(k,149)
        row(d,[('Nội dung bên ngoài|Dữ liệu không tin cậy','warn'),'Agent đọc nội dung|Qua công cụ','Hiểu nhầm dữ liệu|thành chỉ dẫn',('Ngoài ý muốn|Hành động vượt quyền','warn')],26,88)
    elif code=='24':
        d=Diagram(k,138)
        row(d,['Nghi ngờ / né tránh|“AI không đáng tin”',('Hưng phấn quá mức|Vibe coding, tin mù quáng','warn'),('Sử dụng có phê phán|Trạng thái mục tiêu','data')])
    elif code=='25':
        d=Diagram(k,138)
        row(d,['1. Xác định|Vấn đề cần giải quyết','2. Đánh giá|Phương án kiến trúc',('3. Định nghĩa|Tiêu chí rollback','human'),('4. Triển khai|Phạm vi hẹp trước','data')])
    elif code=='E' and i==0:
        d=Diagram(k,188)
        cycle(d,['Draft prompt','Test|Golden set',('Review','human'),'Deploy',('Monitor','data')],feedback='Nếu chất lượng lệch ở Monitor, quay lại Draft.',end_y=145)
    elif code=='E':
        d=Diagram(k,141)
        row(d,['Applyer cá nhân|Phần II','Prompt Engineer|Phụ lục E',('AI SDLC Architect & Manager|Chương 25','data')])
    else:
        raise ValueError(code)
    return d

def figures(path,raw):
    code='E' if path.parent.name=='templates' else path.name[:2]
    ix=0
    pattern=r'<svg(?: class="fd")? viewBox="[^"]+" (role="img" aria-label="[^"]+")>(.*?)</svg>'
    def sub(m):
        nonlocal ix
        if 'flow-spark' not in m[2]:return m[0]
        d=diagram(code,ix);ix+=1
        return d.svg(m[1])
    return re.sub(pattern,sub,raw,flags=re.S),ix

def main():
    count=0; diff=[]
    for directory in ('chapters','templates'):
        for p in sorted((ROOT/directory).glob('*.html')):
            old=p.read_text()
            new,n=figures(p,old)
            count+=n
            if new!=old:diff.append(p)
            if new!=old and '--check' not in sys.argv:p.write_text(new)
    if '--check' in sys.argv and diff:raise SystemExit('Generated SVGs are stale: '+', '.join(p.name for p in diff))
    print(f'{count} generated flowcharts')
if __name__=='__main__':main()
