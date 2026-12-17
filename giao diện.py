# giao diện 6 chức năng
import tkinter as tk
from tkinter import messagebox 
import random
import re
from dungx import (
    build_tree,
    preorder,
    inorder,
    postorder,
    draw_tree
)
from stack_shunting import ExpressionProcessor
from sinh_du_lieu import sinh_dulieu

# lưu giá trị các biến
kho_bien = {}
def tra_cuu_bien(ten):
    return kho_bien[ten]
pr= ExpressionProcessor(tra_cuu_bien)

#hiển thị kết quả
def hien_thi(noi_dung):
    kq.delete('1.0',tk.END)
    kq.insert(tk.END, str(noi_dung))

# kiểm tra ngoặc và biểu thức
def kiem_tra_ngoac():
    try:
        bieu_thuc= vung_nhap.get()
        tokens = pr.tokenize(bieu_thuc)
        pr.validate_tokens(tokens)
        hien_thi('Biểu thức hợp lệ, ngoặc cân bằng')
    except Exception as e:
        messagebox.showerror('Lỗi',str(e))

# Chuyển biểu thức sang hậu 
def chuyen_hau_to():
    try:
        bieu_thuc = vung_nhap.get()
        hau_to, lich_su_stack = pr.infix_to_postfix(bieu_thuc)
        hien_thi('Biểu thức hậu tố:'+ ''.join(hau_to))
    except Exception as e:
        messagebox.showerror('Lỗi',str(e))

# Tính giá trị biểu thức
def tinh_gia_tri():
    try:
        bieu_thuc = vung_nhap.get()
        hau_to, lich_su_stack= pr.infix_to_postfix(bieu_thuc)
        kq = pr.evaluate_postfix(hau_to)
        hien_thi(f'Giá tri biểu thức: {kq}')
    except Exception as e:
        messagebox.showerror('Lỗi',str(e)) 

# Gán giá trị các biến
def gan_bien():
    try:
        noi_dung = nhap_gtri.get().strip()
        cac_bien = noi_dung.split(',')
        bien_moi = {}
        for bien in cac_bien:
            ten, gia_tri = bien.split('=')
            ten=ten.strip()
            gia_tri = float(gia_tri.strip())
            if not ten.isidentifier():
                raise ValueError('Tên biến không hợp lệ')
            bien_moi[ten]= gia_tri
        kho_bien.update(bien_moi)
        hien_thi('Các biến đã gán:'+str(kho_bien))
    except Exception as loi:
        messagebox.showerror('Lỗi',str(loi))

#dựng cây biểu thức
dungx = None
def dung_cay():
    global dungx
    try:
        bieu_thuc = vung_nhap.get()
        hau_to, lich_su_stack = pr.infix_to_postfix(bieu_thuc)  #chuyển trung tố sang hậu tố
        dungx = build_tree(hau_to)  # dựng cây từ hậu tố
        hien_thi('Đã dựng cây biểu thức thành công')
        draw_tree (dungx) #vẽ cây
    except Exception as loi:
        messagebox.showerror('Lỗi dựng cây',str(loi))
    
#In 3 dạng cây biểu thức
def in_ba_dang():
    global dungx
    try:
        if dungx is None:
            bieu_thuc = vung_nhap.gett()
            hau_to, lich_su_stack = pr.infix_to_postfix(bieu_thuc)
            dungx = build_tree(hau_to)
        tien_to = preorder(dungx)
        trung_to = inorder(dungx)
        hau_to = postorder(dungx)
        hien_thi(
            'Dạng tiền tố: '+''.join(tien_to)
            +'\nDạng trung tố: '+''.join(trung_to)
            +'\nDạng hậu tố: '+''.join(hau_to)
        )
    except Exception as loi:
        messagebox.showerror('Lỗi in biểu thức',str(loi))
#sinh biểu thức ngẫu nhiên

def sinh_bieu_thuc():
    n,bieu_thuc = sinh_dulieu()
    vung_nhap.delete(0,tk.END)
    vung_nhap.insert(0,bieu_thuc)

# tạo cửa sổ 
gd = tk.Tk()
gd.title('NHÓM 2, CHỦ ĐỀ 7')
gd.geometry('800x800')
gd.minsize(height = 400,width=400)
gd.resizable(True,True)

#tiêu đề
td = tk.Label(
    gd,
    text = "CHƯƠNG TRÌNH PHÂN TÍCH VÀ TÍNH GIÁ TRỊ BIỂU THỨC TOÁN HỌC",
    font = ('Arial',16,'bold')
)
td.pack(pady = 30)

#nhập biểu thức 
tk.Label(gd, text ='Nhập biểu thức:').pack(anchor='w',padx = 30)
vung_nhap = tk.Entry(gd, width = 75)
vung_nhap.pack(padx=30,pady = 10)
ngau_nhien = tk.Button(
    gd,
    text=" Biểu thức ngẫu nhiên",
    command=sinh_bieu_thuc
)
ngau_nhien.pack(pady=5)

#nhập giá trị biến
tk.Label(gd, text = 'Gán giá trị biến:').pack(anchor='w', padx = 30, pady= 10)
khung_gtri = tk.Frame (gd)
khung_gtri.pack()
nhap_gtri= tk.Entry(khung_gtri, width=75)
nhap_gtri.pack(side='left',padx = 10)

#các nút chức năng
vung_nut=tk.Frame(gd)
vung_nut.pack(pady = 15)
nut = [
    ("Kiểm tra ngoặc",kiem_tra_ngoac),
    ('Chuyển hậu tố',chuyen_hau_to),
    ('Tính giá trị',tinh_gia_tri),
    ('gán biến',gan_bien),
    ('Dựng cây biểu thức',dung_cay),
    ('In 3 dạng biểu thức',in_ba_dang)
]
for i, (name, cmd) in enumerate(nut):
    nut= tk.Button(
        vung_nut,
        text = name,
        width = 20,
        height = 3,
        command = cmd
    )
    nut.grid(column = i//2, row = i%2,padx=8, pady=5)

# Vùng hiển thị kết quả
tk.Label(gd,text ='Kết quả:').pack(anchor='w', padx =30, pady=5)
kq=tk.Text(gd, width= 75, height=12)
kq.pack(padx=30,pady=5)

gd.mainloop()
