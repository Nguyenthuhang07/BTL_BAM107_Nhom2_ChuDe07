import random
import csv
from stack_shunting import ExpressionProcessor
from sinh_du_lieu import sinh_ngau_nhien
import os
rng= random.Random(20)
File = os.path.join(os.path.dirname(os.path.abspath(__file__)),"ket_qua_kiem_thu.csv")
pr = ExpressionProcessor()
#sinh 10 ca bình thường
def ca_thuong():
    danh_sach=[]
    for i in range(10):
        while True:
            n=rng.randrange(10,31,2)
            bieu_thuc = sinh_ngau_nhien(n,rng)
            try:
                hau_to, _ = pr.infix_to_postfix(bieu_thuc)
                pr.evaluate_postfix(hau_to)
                break
            except Exception:
                continue
        danh_sach.append([
            f'BT{i+1:02}',
            "Kiểm tra biểu thức bình thường",
            bieu_thuc,
            'Biểu thức hợp lệ'
        ])
    return danh_sach

# sinh 10 ca biên
def ca_bien():
    danh_sach=[]
    for i in range(10):
        while True:
            n=rng.choice([2, 4, 28, 30])
            bieu_thuc = sinh_ngau_nhien(n,rng)
            try:
                hau_to, _ = pr.infix_to_postfix(bieu_thuc)
                pr.evaluate_postfix(hau_to)
                break
            except Exception:
                continue
        danh_sach.append([
            f'BG{i+1:02}',
            "Kiểm tra trường hợp biên",
            bieu_thuc,
            'Biểu thức hợp lệ'
        ])
    return danh_sach

#sinh 10 ca lỗi
def ca_loi():
    danh_sach =[]
    for i in range(10):
        a=rng.randint(1,100)
        b=rng.randint(1,100)
        cac_loi=[
            f'({a}+{b}',
            f'{a}+{b})',
            f'{a}+',
            f'*{a}+{b}',
            f'{a}/0',
            f'({a}+)*{b}',
            f'({a}*{b}',
            f'{a}++{b}',
            f'{a}+({b}',
            ' '
        ]
        bieu_thuc = cac_loi[i]
        danh_sach.append([
            f'LOI{i+1:02}',
            'Kiểm tra biểu thức lỗi',
            bieu_thuc,
            'Chương trình phải phát hiện lỗi'
        ])
    return danh_sach

#kiểm thử
def kiemthu(ca):
    ma_ca, chuc_nang, bieu_thuc, mong_doi = ca
    try:
        hau_to, _ =pr.infix_to_postfix(bieu_thuc)
        gia_tri=pr.evaluate_postfix(hau_to)
        thuc_te = f'Hợp lệ, giá trị = {gia_tri}'
        if mong_doi =='Biểu thức hợp lệ':
            trang_thai = "Đạt"
        else:
            trang_thai = "Không đạt"
    except Exception as e:
        thuc_te= f'Phát hiện lỗi:{type(e).__name__}'
        if mong_doi=='Chương trình phải phát hiện lỗi':
            trang_thai='Đạt'
        else:
            trang_thai='Không đạt'
    return[
        ma_ca,
        chuc_nang,
        bieu_thuc,
        mong_doi,
        thuc_te,
        trang_thai
    ]

#chạy 30 ca và xuất file
def chay():
    danh_sach_ca =[]
    danh_sach_ca += ca_thuong()
    danh_sach_ca += ca_bien()
    danh_sach_ca += ca_loi()
    ket_qua =[]
    for ca in danh_sach_ca:
        ket_qua.append(kiemthu(ca))
    for ca in ket_qua:
        print(ca)
    # xuất file
    with open(File,'w', newline='',encoding='utf-8-sig')as f:
        writer = csv.writer(f,delimiter=',')
        writer.writerow([
            'Mã ca',
            'Chức năng kiểm thử',
            'Mong đợi',
            'Thực tế',
            'Trang thái'
        ])
        writer.writerows(ket_qua)
    print('đã xuất file',File)
if __name__ =='__main__':
    chay()
