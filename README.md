# project_cs1
explain
1. Nearest Neighbor (tham lam)

Cách làm: xuất phát từ H0, mỗi bước đi tới lỗ chưa khoan gần nhất, đến khi hết lỗ thì quay về H0.

Độ phức tạp: thời gian O(n²), vì có khoảng n bước và mỗi bước xét tối đa n lỗ. Bộ nhớ phụ O(n).

Ưu: rất đơn giản, rất nhanh, chạy tốt với hàng nghìn lỗ.
Nhược: chỉ nhìn một bước trước mắt nên hay để lại đoạn quay về rất dài hoặc đường cắt chéo. Trong các bộ đã chạy, gap từ khoảng 14% đến 28%.

2. 2-opt (cải tiến cục bộ)

Cách làm: lấy đường của NN, thử đảo ngược từng đoạn T[i..j]. Đường ngắn hơn thì giữ lại. Lặp đến khi một lượt không còn cải thiện.

Độ phức tạp: mỗi lượt có khoảng n²/2 cặp (i, j), mỗi cặp tính lại độ dài mất O(n), nên là O(n³) mỗi lượt. Nếu có k lượt thì là O(k·n³). Bộ nhớ phụ O(n).

Có thể giảm còn O(n²) mỗi lượt bằng cách chỉ so 2 cạnh bị bỏ với 2 cạnh mới thêm. Code hiện tại vẫn tính lại cả đường để bám đúng thuật toán trong đề.

Ưu: cải thiện NN rõ rệt, gỡ được các chỗ cắt chéo, vẫn nhanh (n = 200 mất khoảng 1 giây trên máy chạy thử).
Nhược: không bảo đảm tối ưu vì có thể kẹt ở cực tiểu cục bộ. Kết quả phụ thuộc vào đường ban đầu.

3. Held–Karp (quy hoạch động)

Cách làm: tính đường ngắn nhất từ H0 qua tập lỗ S và kết thúc ở j, đi từ tập nhỏ đến tập lớn:

F(S, j) = min [ F(S \ {j}, k) + d(k, j) ], với k ∈ S \ {j}

Sau đó cộng đoạn về H0, lấy giá trị nhỏ nhất, rồi truy vết bằng P(S, j) để ra thứ tự khoan.

Độ phức tạp: thời gian O(n²·2ⁿ), bộ nhớ O(n·2ⁿ).

Ưu: chắc chắn cho lời giải tối ưu, nên dùng làm mốc để tính gap. Nhanh hơn rất nhiều so với vét cạn O((n−1)!).
Nhược: thời gian và bộ nhớ tăng theo hàm mũ. Với code Python này, n = 18 mất vài giây, còn n = 50 thì không khả thi.
