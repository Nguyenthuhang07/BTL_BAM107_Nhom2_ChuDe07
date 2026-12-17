
import bisect  # Tìm kiếm nhị phân trên danh sách đã sắp xếp (dùng cho đối chứng)
import random  # Sinh số ngẫu nhiên nếu cần kiểm thử
import re      # Biểu thức chính quy kiểm tra định dạng số
import string  # Hằng chuỗi ký tự nếu cần sinh tên biến
import time    # Đo thời gian thực thi cho phần thực nghiệm

# Bảng toán tử nhị phân, dùng chung cho dựng cây và tính giá trị
OPS = {"+": lambda a, b: a + b, "-": lambda a, b: a - b,
       "*": lambda a, b: a * b, "/": lambda a, b: a / b}
INT_RE = re.compile(r"[+-]?\d+")  # Khớp số nguyên có dấu hoặc không dấu
NUM_RE = re.compile(r"[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?")  # loại inf, nan, 1_000


class Node:
    # Nút cây: val là số, tên biến hoặc toán tử
    __slots__ = ("val", "left", "right")  # Giới hạn thuộc tính cố định để tiết kiệm bộ nhớ

    def __init__(self, val, left=None, right=None):
        self.val, self.left, self.right = val, left, right  # Gán giá trị nút, con trái và con phải


def is_number(text):
    return NUM_RE.fullmatch(text) is not None  # Trả về True nếu chuỗi khớp hoàn toàn mẫu số hợp lệ


## 1. DỰNG CÂY TỪ HẬU TỐ
def build_tree(postfix):
    # Dựng cây biểu thức từ list token hậu tố, ví dụ ["x", "y", "+", "2", "*"]
    if not postfix:
        raise ValueError("Danh sách token hậu tố rỗng, không thể dựng cây.")  # Báo lỗi nếu danh sách rỗng
    stack = []  # Ngăn xếp lưu các nút cây trung gian
    for tok in postfix:
        if tok in OPS:  # Nếu token là toán tử nhị phân
            if len(stack) < 2:
                raise ValueError(f"Thiếu toán hạng cho toán tử '{tok}'.")  # Báo lỗi nếu không đủ 2 toán hạng
            right = stack.pop()  # Lấy toán hạng phải từ đỉnh ngăn xếp
            left = stack.pop()   # Lấy toán hạng trái tiếp theo
            stack.append(Node(tok, left, right))  # Ghép thành nút toán tử và đẩy lại vào ngăn xếp
        elif is_number(tok):  # Nếu token là số hợp lệ
            stack.append(Node(int(tok) if INT_RE.fullmatch(tok) else float(tok)))  # Ép kiểu int hoặc float
        elif tok.isidentifier():  # Nếu token là tên biến hợp lệ
            stack.append(Node(tok))  # Tạo nút lá chứa tên biến
        else:
            raise ValueError(f"Token không hợp lệ: '{tok}'.")  # Báo lỗi nếu gặp token lạ
    if len(stack) != 1:
        raise ValueError("Biểu thức hậu tố không hợp lệ (thừa hoặc thiếu toán hạng).")  # Cây hợp lệ chỉ còn 1 gốc
    return stack[0]  # Trả về nút gốc của cây


## 2. BA KIỂU DUYỆT (lặp bằng ngăn xếp: O(n), không sập với cây sâu)
def preorder(root):
    # Tiền tố: Nút -> Trái -> Phải
    out, st = [], [root]  # `out` chứa kết quả, `st` là ngăn xếp duyệt lặp
    while st:
        n = st.pop()  # Lấy nút hiện tại
        if n:
            out.append(str(n.val))  # Ghi giá trị nút trước
            st += [n.right, n.left]  # Đẩy phải trước, trái sau để duyệt trái trước
    return out


def _post_nodes(root):
    # Danh sách nút theo thứ tự Trái -> Phải -> Nút (duyệt Nút-Phải-Trái rồi đảo)
    out, st = [], [root]
    while st:
        n = st.pop()
        if n:
            out.append(n)  # Ghi nút theo thứ tự Nút -> Phải -> Trái
            st += [n.left, n.right]  # Đẩy trái trước, phải sau để lấy phải trước
    return out[::-1]  # Đảo ngược để thành Trái -> Phải -> Nút


def postorder(root):
    # Hậu tố: Trái -> Phải -> Nút
    return [str(n.val) for n in _post_nodes(root)]  # Lấy chuỗi giá trị của từng nút theo thứ tự hậu tố


def inorder(root):
    # Trung tố có ngoặc; chuỗi trong ngăn xếp là mảnh cần in ra
    out, st = [], [root]
    while st:
        n = st.pop()
        if isinstance(n, str):
            out.append(n)  # Mảnh dấu ngoặc hoặc toán tử thì thêm trực tiếp vào `out`
        elif n is None:
            continue  # Bỏ qua nút rỗng
        elif n.left is None and n.right is None:
            out.append(str(n.val))  # Nút lá không cần dấu ngoặc bao quanh
        else:
            st += [")", n.right, f" {n.val} ", n.left, "("]  # Đẩy ngược thứ tự để lấy ra đúng `( trái op phải )`
    return "".join(out)  # Ghép toàn bộ mảnh thành chuỗi trung tố


## 3. TÍNH GIÁ TRỊ CÂY
def _apply(op, a, b):
    if op not in OPS:
        raise ValueError(f"Toán tử không hợp lệ: '{op}'.")  # Báo lỗi nếu toán tử không có trong `OPS`
    if op == "/" and b == 0:
        raise ZeroDivisionError("Lỗi chia cho 0 khi tính giá trị biểu thức.")  # Chặn phép chia cho 0
    return OPS[op](a, b)  # Thực hiện phép toán tương ứng


def _leaf(node, var_table):
    if isinstance(node.val, (int, float)):
        return node.val  # Trả về trực tiếp giá trị hằng số
    found, val = var_table.get(node.val)  # Tra cứu biến trong bảng biến
    if not found:
        raise KeyError(f"Biến '{node.val}' chưa được gán giá trị.")  # Báo lỗi nếu biến chưa được gán
    return val


def eval_tree(node, var_table, depth=0, max_depth=500):
    # ĐỆ QUY tính giá trị cây (theo đề); chặn độ sâu để báo lỗi đệ quy quá sâu
    if node is None:
        raise ValueError("Cây biểu thức rỗng, không thể tính giá trị.")  # Cây rỗng không tính được
    if depth > max_depth:
        raise RecursionError("Biểu thức lồng quá sâu, vượt giới hạn đệ quy cho phép.")  # Vượt ngưỡng độ sâu cho phép
    if node.left is None and node.right is None:
        return _leaf(node, var_table)  # Điều kiện dừng đệ quy tại nút lá
    a = eval_tree(node.left, var_table, depth + 1, max_depth)   # Tính đệ quy nhánh trái
    b = eval_tree(node.right, var_table, depth + 1, max_depth)  # Tính đệ quy nhánh phải
    return _apply(node.val, a, b)  # Gộp kết quả hai nhánh tại nút toán tử


def eval_tree_iter(root, var_table):
    # Bản LẶP cho cây rất sâu (10^5 token), dùng khi chạy thực nghiệm
    if root is None:
        raise ValueError("Cây biểu thức rỗng, không thể tính giá trị.")  # Cây rỗng không tính được
    vals = []  # Ngăn xếp lưu giá trị trung gian khi duyệt hậu tố
    for n in _post_nodes(root):
        if n.left is None and n.right is None:
            vals.append(_leaf(n, var_table))  # Đẩy giá trị nút lá vào ngăn xếp
        else:
            b = vals.pop()  # Lấy toán hạng phải
            vals.append(_apply(n.val, vals.pop(), b))  # Lấy toán hạng trái, tính toán rồi đẩy kết quả lên
    return vals[0]  # Giá trị cuối cùng của biểu thức


## 4. BẢNG BIẾN TỰ CÀI ĐẶT (mảng sắp xếp theo tên + tìm kiếm nhị phân)
class VarTable:
    def __init__(self):
        self.items = []  # mỗi phần tử: [tên, giá trị]

    def _find(self, name):
        # Tìm nhị phân: (tìm_thấy, vị_trí) - vị trí chèn nếu chưa có
        lo, hi = 0, len(self.items) - 1  # Khởi tạo hai biên tìm kiếm nhị phân
        while lo <= hi:
            mid = (lo + hi) // 2  # Chỉ số giữa
            key = self.items[mid][0]  # Tên biến tại vị trí giữa
            if key == name:
                return True, mid  # Tìm thấy tại vị trí `mid`
            if key < name:
                lo = mid + 1  # Thu hẹp sang nửa phải
            else:
                hi = mid - 1  # Thu hẹp sang nửa trái
        return False, lo  # Không thấy; `lo` là vị trí chèn giữ đúng thứ tự tăng dần

    def set_var(self, name, val, overwrite=True):
        if not name.isidentifier():
            raise ValueError(f"Tên biến không hợp lệ: '{name}'.")  # Tên biến sai định danh
        if isinstance(val, bool) or not isinstance(val, (int, float)):
            raise ValueError(f"Giá trị của biến '{name}' phải là số.")  # Loại `bool` và các kiểu không phải số
        found, pos = self._find(name)  # Tìm vị trí biến bằng tìm kiếm nhị phân
        if not found:
            self.items.insert(pos, [name, val])  # Chèn cặp mới vào đúng vị trí đã sắp xếp
        elif overwrite:
            self.items[pos][1] = val  # Ghi đè giá trị nếu được phép
        else:
            raise KeyError(f"Khóa/biến '{name}' bị trùng.")  # Báo lỗi khi trùng khóa và `overwrite=False`

    def get(self, name):
        # Trả về (tim_thay, gia_tri)
        found, pos = self._find(name)  # Tìm biến bằng tìm kiếm nhị phân
        return (True, self.items[pos][1]) if found else (False, None)


def verify_table(var_table, raw_dict, test_keys):
    # ĐỐI CHỨNG bằng dict + sorted + bisect (chỉ dùng để kiểm tra)
    names = [it[0] for it in var_table.items]  # Danh sách tên biến hiện có trong bảng biến
    if any(names[i] >= names[i + 1] for i in range(len(names) - 1)):
        raise AssertionError("Bảng biến không còn đúng thứ tự tăng dần.")  # Kiểm tra mảng có bị lệch thứ tự không
    sorted_keys = sorted(raw_dict)  # Danh sách khóa sắp xếp từ `dict` đối chứng
    for key in test_keys:
        pos = bisect.bisect_left(sorted_keys, key)  # Tìm vị trí khóa bằng `bisect_left`
        found = pos < len(sorted_keys) and sorted_keys[pos] == key  # Kiểm tra khóa có tồn tại không
        if var_table.get(key) != (found, raw_dict[key] if found else None):
            raise AssertionError(f"Lệch kết quả ở biến '{key}'")  # Báo lỗi nếu kết quả không khớp đối chứng
    print("Đối chứng bảng biến (dict + sorted + bisect) khớp 100%.")


## 5. VẼ HÌNH CÂY BIỂU THỨC (cho cây nhỏ, tối đa ~63 nút)
def draw_tree(root, title="Cây biểu thức", max_nodes=63, save_path=None):
    import matplotlib.pyplot as plt  # Nhập `matplotlib` bên trong hàm để vẽ cây

    # Đếm nút (lặp) để chặn cây quá lớn, vẽ sẽ không đọc được
    count, st = 0, [root]
    while st:
        n = st.pop()
        if n:
            count += 1  # Tăng biến đếm số nút
            st += [n.left, n.right]  # Đẩy hai con vào ngăn xếp để đếm tiếp
    if count > max_nodes:
        raise ValueError(f"Cây có {count} nút, quá lớn để vẽ (tối đa {max_nodes}).")  # Chặn cây quá lớn

    pos, counter = {}, [0]  # `pos` lưu tọa độ từng nút, `counter` đếm thứ tự ngang

    def layout(n, depth):
        # Trung tố: x tăng dần theo thứ tự duyệt giữa, y theo độ sâu
        if n is None:
            return
        layout(n.left, depth + 1)  # Duyệt con trái trước
        pos[id(n)] = (counter[0], -depth)  # Gán tọa độ `(x, -depth)` cho nút hiện tại
        counter[0] += 1  # Tăng tọa độ ngang cho nút kế tiếp
        layout(n.right, depth + 1)  # Duyệt con phải sau

    layout(root, 0)  # Tính tọa độ toàn cây bắt đầu từ gốc (độ sâu 0)

    fig, ax = plt.subplots(figsize=(max(5, count * 0.6), max(3, 0.9 * (-min(y for _, y in pos.values()) + 1))))  # Tạo khung vẽ vừa với cây
    st = [root]
    while st:  # vẽ cạnh trước, nút sau để nút nằm đè lên cạnh
        n = st.pop()
        for child in (n.left, n.right):
            if child:
                (x1, y1), (x2, y2) = pos[id(n)], pos[id(child)]  # Lấy tọa độ nút cha và nút con
                ax.plot([x1, x2], [y1, y2], "-", color="gray", zorder=1)  # Vẽ đường nối cha - con
                st.append(child)
    st = [root]
    while st:
        n = st.pop()
        x, y = pos[id(n)]
        is_op = n.val in OPS  # Kiểm tra nút là toán tử hay toán hạng
        ax.text(x, y, str(n.val), ha="center", va="center", fontsize=12, zorder=2,
                bbox=dict(boxstyle="circle,pad=0.35",
                          fc="#ffd9a0" if is_op else "#cfe8ff", ec="black"))  # Vẽ vòng tròn và nhãn giá trị nút
        st += [c for c in (n.left, n.right) if c]
    ax.set_title(title)  # Đặt tiêu đề hình cây
    ax.axis("off")  # Ẩn trục tọa độ
    ax.margins(0.1)  # Thêm lề xung quanh hình
    if save_path:
        fig.savefig(save_path, dpi=120, bbox_inches="tight")  # Lưu hình ra file nếu có chỉ định `save_path`
    plt.show()  # Hiển thị hình cây


## 6. THỰC NGHIỆM: THỜI GIAN THEO SỐ TOKEN (kiểm tra O(n))
def plot_time(sizes=(1000, 5000, 10000, 20000, 50000, 100000), save_path=None):
    import matplotlib.pyplot as plt  # Nhập `matplotlib` để vẽ biểu đồ thời gian

    vt = VarTable()  # Khởi tạo bảng biến rỗng
    t_build, t_eval = [], []  # Danh sách lưu thời gian dựng cây và tính giá trị (ms)
    for n in sizes:
        toks = ["1"] + ["1", "+"] * ((n - 1) // 2)   # 1+1+1+... (cây lệch, sâu nhất)
        t0 = time.perf_counter()  # Bắt đầu bấm giờ dựng cây
        tree = build_tree(toks)  # Dựng cây biểu thức
        t1 = time.perf_counter()  # Kết thúc dựng cây / bắt đầu bấm giờ tính giá trị
        eval_tree_iter(tree, vt)  # Tính giá trị cây bằng bản lặp
        t2 = time.perf_counter()  # Kết thúc tính giá trị
        t_build.append((t1 - t0) * 1000)  # Lưu thời gian dựng cây (đổi ra ms)
        t_eval.append((t2 - t1) * 1000)   # Lưu thời gian tính giá trị (đổi ra ms)
    plt.figure(figsize=(7, 4))  # Tạo khung biểu đồ thực nghiệm
    plt.plot(sizes, t_build, "o-", label="Dựng cây")  # Vẽ đường thời gian dựng cây
    plt.plot(sizes, t_eval, "s-", label="Tính giá trị cây")  # Vẽ đường thời gian tính giá trị cây
    plt.xlabel("Số token")  # Nhãn trục hoành
    plt.ylabel("Thời gian (ms)")  # Nhãn trục tung
    plt.title("Thời gian xử lý theo số token (kỳ vọng O(n))")  # Tiêu đề biểu đồ
    plt.grid(True)  # Bật lưới hỗ trợ đọc số liệu
    plt.legend()  # Hiện chú thích hai đường
    if save_path:
        plt.savefig(save_path, dpi=120, bbox_inches="tight")  # Lưu biểu đồ ra file nếu có `save_path`
    plt.show()  # Hiển thị biểu đồ
    for n, a, b in zip(sizes, t_build, t_eval):
        print(f"  {n:>7} token: dựng {a:8.2f} ms | tính {b:8.2f} ms")  # In bảng thời gian từng kích thước `n`