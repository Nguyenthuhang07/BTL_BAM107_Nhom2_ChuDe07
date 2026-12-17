import random
import re

#hàm sinh biểu thức ngẫu nhiên
def sinh_ngau_nhien(n,rng):
    sochuso=(n+1)//2
    tokens= []
    for i in range (sochuso):
        number = rng.randint(1,100)
        tokens.append(str(number))
        #sinh toán tử ngẫu nhiên
        if i < sochuso - 1:
            dau=rng.choice(['+','-','*','/'])
            tokens.append(dau)
    #chọn ngẫu nhiên vị trí đặt ngoặc
    if sochuso>=3 :
        ngoac = rng.randint(1, sochuso//2)
        cac_cap_ngoac =[]
        for i in range(ngoac):
            vi_tri= rng.randint(0,sochuso -3)
            ket_thuc = rng.randint(vi_tri+2,sochuso-1)
            cac_cap_ngoac.append((vi_tri,ket_thuc))
        cac_cap_ngoac.sort(key=lambda x:(x[0],-x[1]))
        for vi_tri, ket_thuc in cac_cap_ngoac:
            dau=vi_tri*2
            cuoi = ket_thuc*2
            tokens[dau]='('+tokens[dau]
            tokens[cuoi]=tokens[cuoi]+')'
    
    return ' '.join(tokens)

#hàm đếm số token
def dem_token(bieu_thuc):
    tokens= re.findall(r'\d+|[+\-*/()]',bieu_thuc)
    return len(tokens)

#hàm sinh dữ liệu
def sinh_dulieu():
    rng =random.Random(30)
    # sinh kích thước ngẫu nhiên từ 1000 đến 100000 token
    n=rng.randrange(1000,100000,2)
    #sinh biểu thức theo kích thước đã chọn
    bieu_thuc= sinh_ngau_nhien(n,rng)
    return n,bieu_thuc

if __name__ =="__main__":
    rng= random.Random(30)
    n = rng.randrange(1000,10000,2)
    bieu_thuc = sinh_ngau_nhien(n,rng)
    print('biểu thức',bieu_thuc)

