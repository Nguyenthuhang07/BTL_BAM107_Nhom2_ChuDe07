import random
import time
from matplotlib import pyplot
from stack_shunting import ExpressionProcessor
from sinh_du_lieu import sinh_ngau_nhien
from dungx import build_tree, eval_tree_iter, VarTable
plt=pyplot
pr = ExpressionProcessor()

vt=VarTable()
ds_token = [1000,5000,10000,50000,100000]
#biểu đồ thời gian xử lý
def bieu_do_thoi_gian():
    rng= random.Random(20)
    tg_chuyen =[]
    tg_tinh = []
    tg_dung_cay =[]
    tg_tinh_cay =[]
    so_lan =5
    for n in ds_token:
        while True:
            bieu_thuc = sinh_ngau_nhien(n,rng)
            try:
                hau_to, lich_su_stack = pr.infix_to_postfix(bieu_thuc)
                pr.evaluate_postfix(hau_to)
                break
            except ZeroDivisionError:
                continue
        so_token = len(pr.tokenize(bieu_thuc))
        tong_chuyen = []
        tong_tinh= []
        tong_dung_cay =[]
        tong_tinh_cay=[]
        for i in range (so_lan):
            t1 = time.perf_counter() #thời gian chuyển trung tố sang hậu tố
            hau_to , lich_su_stack = pr.infix_to_postfix(bieu_thuc)
            t2=time.perf_counter()
            pr.evaluate_postfix(hau_to) # thời gian tính giá trị hậu tố
            t3 = time.perf_counter()
            cay=build_tree(hau_to) #thời gian dựng cây
            t4=time.perf_counter()
            eval_tree_iter(cay,vt)#thời gian tính giá trị cây
            t5=time.perf_counter()
            tong_chuyen.append(t2 - t1)
            tong_tinh.append(t3-t2)
            tong_dung_cay.append(t4-t3)
            tong_tinh_cay.append(t5-t4)
        #tính thời gian trung bình
        tg_chuyen.append(min(tong_chuyen)*1000)
        tg_tinh.append (min(tong_tinh)*1000)
        tg_dung_cay.append(min(tong_dung_cay)*1000)
        tg_tinh_cay.append(min(tong_tinh_cay)*1000)
        print('số token: ',so_token)
        print('thời gian chuyển biểu thức sang dạng hậu tố:',tg_chuyen[-1],'ms')
        print('thời gian tính:',tg_tinh[-1],'ms')
        print('thời gian dựng cây:',tg_dung_cay[-1],'ms')
        print('thời gian tính cây:',tg_tinh_cay[-1],'ms')

    #vẽ biểu đồ
    plt.figure(figsize=(9,5))
    plt.plot(ds_token,tg_chuyen,marker = 'o', label = 'chuyển trung tố sang hậu tố')
    plt.plot (ds_token,tg_tinh, marker ='s',label= 'tính giá trị')
    plt.plot(ds_token,tg_dung_cay, marker='^',label='dựng cây biểu thức')
    plt.plot(ds_token,tg_tinh_cay,marker = 'D', label='tính giá trị cây')
    plt.xlabel('số lượng token(token)')
    plt.ylabel('thời gian xử lý(ms)')
    plt.title('Biểu đồ thời gian xử lý theo số lượng token')
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.show()

def bieu_do_dosaunganxep():
    rng= random.Random(20)
    plt.figure(figsize=(11,6))
    for n in ds_token:
        bieu_thuc = sinh_ngau_nhien(n,rng) #sinh biểu thức
        hau_to, lich_su_stack = pr.infix_to_postfix(bieu_thuc) #chuyển sang hậu tố và lấy lịch sử ngăn
        buoc = list(range(1,len(lich_su_stack)+1))
        #vẽ đường biểu diễn
        plt.plot(buoc, lich_su_stack, linewidth=1, label=f'{n}token')
        print(
            f'{n} token: số bước ghi nhận = {len(lich_su_stack)}',
            f'độ sâu lớn nhất: {max(lich_su_stack)}'
        )
    plt.xlabel('bước xử lý')
    plt.ylabel('độ sâu ngăn xếp(phần tử)')
    plt.title('độ sâu ngăn xếp theo số lượng token')
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    plt.show()

bieu_do_thoi_gian()  
bieu_do_dosaunganxep()