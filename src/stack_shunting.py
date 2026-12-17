class Stack:
    def __init__(self):
        self.items = []

    def is_empty(self):
        return len(self.items) == 0

    def push(self, x):
        self.items.append(x)

    def pop(self):
        if self.is_empty():
            raise IndexError("Ngan xep rong, khong the pop")
        return self.items.pop()

    def peek(self):
        if self.is_empty():
            return None
        return self.items[-1]

    def size(self):
        return len(self.items)


class ExpressionProcessor:
    def __init__(self, variable_lookup_func=None):
        self.uu_tien = {'+': 1, '-': 1, '*': 2, '/': 2, '^': 3}
        self.tra_cuu_bien = variable_lookup_func

    # Tach bieu thuc thanh danh sach cac token
    def tokenize(self, bieu_thuc):
        ds_token = []
        i = 0
        n = len(bieu_thuc)

        while i < n:
            c = bieu_thuc[i]

            if c == ' ' or c == '\t':
                i += 1
                continue

            # Doc so nguyen va so thap phan
            if c.isdigit() or c == '.':
                so = ''
                dem_cham = 0
                while i < n and (bieu_thuc[i].isdigit() or bieu_thuc[i] == '.'):
                    if bieu_thuc[i] == '.':
                        dem_cham += 1
                        if dem_cham > 1:
                            raise ValueError("Loi cu phap: So co nhieu dau cham thap phan")
                    so += bieu_thuc[i]
                    i += 1
                ds_token.append(so)
                continue

            # Doc ten bien
            if c.isalpha() or c == '_':
                bien = ''
                while i < n and (bieu_thuc[i].isalnum() or bieu_thuc[i] == '_'):
                    bien += bieu_thuc[i]
                    i += 1
                ds_token.append(bien)
                continue

            # Doc toan tu va dau ngoac
            if c in '+-*/^()':
                # Xu ly dau tru don ngoi (vi du: -5 hoac (-3 + 2))
                if c == '-':
                    if len(ds_token) == 0 or ds_token[-1] in '(+-*/^':
                        ds_token.append('0')
                ds_token.append(c)
                i += 1
                continue

            raise ValueError(f"Ky tu khong hop le: {c}")

        return ds_token

    # Kiem tra ngoac can bang va loi cu phap co ban
    def validate_tokens(self, ds_token):
        if len(ds_token) == 0:
            raise ValueError("Bieu thuc dang trong")

        st_ngoac = Stack()
        truoc_do = ""  # SO_BIEN, TOAN_TU, NGOAC_MO, NGOAC_DONG

        for tok in ds_token:
            if tok == '(':
                if truoc_do == "SO_BIEN" or truoc_do == "NGOAC_DONG":
                    raise ValueError("Thieu toan tu truoc dau '('")
                st_ngoac.push(tok)
                truoc_do = "NGOAC_MO"

            elif tok == ')':
                if st_ngoac.is_empty():
                    raise ValueError("Du dau dong ngoac ')'")
                if truoc_do == "TOAN_TU" or truoc_do == "NGOAC_MO" or truoc_do == "":
                    raise ValueError("Thieu toan hang truoc dau ')'")
                st_ngoac.pop()
                truoc_do = "NGOAC_DONG"

            elif tok in self.uu_tien:
                if truoc_do == "TOAN_TU" or truoc_do == "NGOAC_MO" or truoc_do == "":
                    raise ValueError(f"Thieu toan hang truoc phep tinh '{tok}'")
                truoc_do = "TOAN_TU"

            else:
                if truoc_do == "SO_BIEN" or truoc_do == "NGOAC_DONG":
                    raise ValueError(f"Thieu toan tu truoc '{tok}'")
                truoc_do = "SO_BIEN"

        if not st_ngoac.is_empty():
            raise ValueError("Thieu dau dong ngoac ')'")
        if truoc_do == "TOAN_TU":
            raise ValueError(f"Thieu toan hang sau phep tinh '{ds_token[-1]}'")

        return True

    # Chuyen trung to sang hau to (Shunting-yard)
    def infix_to_postfix(self, bieu_thuc):
        ds_token = self.tokenize(bieu_thuc)
        self.validate_tokens(ds_token)

        st_toan_tu = Stack()
        hau_to = []
        lich_su_stack = []

        for tok in ds_token:
            if tok == '(':
                st_toan_tu.push(tok)
            elif tok == ')':
                while not st_toan_tu.is_empty() and st_toan_tu.peek() != '(':
                    hau_to.append(st_toan_tu.pop())
                st_toan_tu.pop()
            elif tok in self.uu_tien:
                while not st_toan_tu.is_empty() and st_toan_tu.peek() != '(':
                    dinh = st_toan_tu.peek()
                    if tok != '^' and self.uu_tien[tok] <= self.uu_tien[dinh]:
                        hau_to.append(st_toan_tu.pop())
                    elif tok == '^' and self.uu_tien[tok] < self.uu_tien[dinh]:
                        hau_to.append(st_toan_tu.pop())
                    else:
                        break
                st_toan_tu.push(tok)
            else:
                hau_to.append(tok)

            lich_su_stack.append(st_toan_tu.size())

        while not st_toan_tu.is_empty():
            hau_to.append(st_toan_tu.pop())
            lich_su_stack.append(st_toan_tu.size())

        return hau_to, lich_su_stack

    # Tinh gia tri bieu thuc hau to
    def evaluate_postfix(self, hau_to):
        st_gia_tri = Stack()

        for tok in hau_to:
            if tok in self.uu_tien:
                if st_gia_tri.size() < 2:
                    raise ValueError("Bieu thuc loi, khong du so de tinh")
                b = st_gia_tri.pop()
                a = st_gia_tri.pop()

                if tok == '+':
                    st_gia_tri.push(a + b)
                elif tok == '-':
                    st_gia_tri.push(a - b)
                elif tok == '*':
                    st_gia_tri.push(a * b)
                elif tok == '/':
                    if b == 0:
                        raise ZeroDivisionError("Loi chia cho 0")
                    st_gia_tri.push(a / b)
                elif tok == '^':
                    st_gia_tri.push(a ** b)
            else:
                try:
                    so = float(tok)
                except ValueError:
                    if self.tra_cuu_bien is None:
                        raise NameError(f"Chua co gia tri cho bien '{tok}'")
                    so = self.tra_cuu_bien(str(tok))
                st_gia_tri.push(so)

        if st_gia_tri.size() != 1:
            raise ValueError("Du thua toan hang trong bieu thuc")

        return st_gia_tri.pop()
