# HARIGANE 12　左右が同時に見落とす二問を探す

[総括](README.md) · [English overview](EN.md) · [Integer certificate](six.py)

**Claim.** Under the fixed rule below, the number of sites from which a fresh unit direction can be identified by an ordered pair of two-step responses is 0, 0, 2, 4, 6 after 0 through 4 preparation steps. The result holds throughout a box of independent initial perturbations of ±10⁻⁷ radians. Identification assumes an external observer who knows the prepared state and can resolve exact directions.

## 準備と照会

六席を 0 から 5 とし、添字は6で割った余りを使う。各席の印 z は平面上の長さ1のベクトル。初期角は順に 19°, −17°, 9°, −3°, 5°, −13°。全席が直前の状態から同時に計算する。内積を dot、長さ1への正規化を unit と書く。

~~~text
uᵢ = zᵢ₋₁ + zᵢ + zᵢ₊₁
zᵢ′ = unit(uᵢ + 2 dot(zᵢ,uᵢ) zᵢ)
~~~

11では u に全体の和を使った。12では両隣と自分だけを使う。両方とも、二成分 (a,b) を対称行列 X = [[a,b],[b,−a]] に移し、和 u の行列を U とすると、三つの挿入位置の和 X²U + XUX + UX² を正規化した式である。X² = I と XU + UX = 2 dot(z,u) I から直ちに従う。

各準備時刻の**コピー**で席 i の印だけを任意の単位方向 x に置き換える。同じ規則で二拍進め、席 i+2 と i−2 の向きを、この順で読む。問いごとに新たにコピーを取り、試験結果を準備に戻さない。二問 x と y に同じ組が返ったとき、その二問を「見落とした」と呼ぶ。

## 片側の判定

左右各側について C を準備時点の一席先と二席先の和とする。

~~~text
C₊ = zᵢ₊₁ + zᵢ₊₂       C₋ = zᵢ₋₁ + zᵢ₋₂
~~~

**片側が二問を見落とすのは、C+x と C+y の向きが同じとき、かつそのときに限る。**

自席の角を a、局所和の角を ψ とすると、更新後の角は次の式になる。微分にはラジアンを用いる。

~~~text
h(a,ψ) = ψ + arg(2 + exp(2i(a−ψ)))
∂h/∂ψ = 3 / (5 + 4 cos(2(a−ψ))) > 0
~~~

差が直角未満なら、更新後の角は a と ψ の間にある。自席に平行な成分だけを三倍するからだ。従って準備中の角は初期の ±20° 内にとどまる。

一拍目に x の影響が届くのは自席と両隣だけ。片側の隣の角は h(a,arg(C+x)) になる。C の長さは 2 cos 20° 以上。C を中心とする半径1の円に原点から接線を引けば、arg(C+x) の絶対値は 20° + arcsin(1/(2 cos 20°)) < 52.2°。隣の更新角 v もこの範囲にある。問いを置いた席自体も局所和が長さゼロになることはなく、その更新角は絶対値 82.2° 未満である。

二拍目、二席先の局所和は K + exp(iv)。K は一拍目の二席先と三席先の和で x に依存せず、その角は ±20° 内。r = |K|、Δ = v − arg K とすると、

~~~text
d arg(K + exp(iv)) / dv = (1 + r cos Δ) / (1 + r² + 2r cos Δ) > 0
~~~

これは |Δ| < 72.2° から従う。最後の h も和の角について狭義増加。角の折り返しもないので、最初の和で生じた方向差がちょうどそのまま「異なるかどうか」として伝わる。

## 両側の判定

![席0で二つの外点を通る直線が円を横切る場合と、外れる場合](six.svg)

C の長さは1より大きい。外点 −C から同じ向きに見える異なる二点 x,y は、単位円を貫く直線の二交点である。片側だけならそういう直線は必ずある。

両方が同時に見落とす二点は、両外点 −C₊, −C₋ をともに通る直線上にある。二つの外点が重なれば、全ての見落としが共通する。異なる場合は直線が一意に定まる。原点からの距離 D は

~~~text
D = |det(C₊, C₋)| / |C₊ − C₋|
~~~

- D < 1 なら、取り違える異なる二問がちょうど一組ある。
- D = 1 なら接点は一つ。異なる二問は重ならない。
- D > 1 なら円を外れる。やはり異なる二問は重ならない。

図の黄色い点は二つの外点が非常に近く、ほぼ一つに見えている。図上の接触では判定しない。

|準備の拍数|席0, 3|席1, 4|席2, 5|単射の席数|
|---:|---:|---:|---:|---:|
|0|0|0|0|0|
|1|0.432148|0.331105|0.113175|0|
|2|1.110898|0.906795|0.340116|2|
|3|1.719853|1.580987|0.807196|4|
|4|1.942029|1.905711|1.471378|6|

D は初期角を動かさない場合の表示用近似。対向席では二つの和の順が逆になる。[six.py](six.py) は各席を別々に計算し、次の量の厳密な正負を整数区間で確かめる。

~~~text
det(C₊, C₋)² − |C₊ − C₋|²
~~~

正なら単射、負なら見落としがある。ゼロを含む区間は未判定。接線と外点一致をこの符号だけで区別しない。π は Machin の公式と交代級数で囲い、初期の正弦と余弦は40次まで、余りを 1/41! 以下とした。独立な角度の揺れは各成分の誤差に加える。浮動小数点の丸めや円周の標本密度に判定は依存しない。

## 比較と限界

**一次近似。** 角度で準備の一歩を同方向の近くで一次近似すると (7θᵢ + θᵢ₋₁ + θᵢ₊₁)/9。初期列は三周期 (8,−6,−2)° と二周期 (11,−11)° の和で、それぞれ一拍ごとに 2/3 倍、5/9 倍される。どちらの周期も右隣二席の角度の和と左隣二席の角度の和が等しい。従って両外点が原点から同じ方向に並び、直径の両端を常に取り違える。照会の二拍は元の規則に戻している。この比較は記載した初期列そのものに対するもの。

**全体和。** 11の全体和をそのまま使うと、問いを置く席以外の和 W は長さ1を超える。W と同じ向き、逆の向きの二問では、全体和の向きも自席の軸への射影も変わらず、一拍で全状態が一致する。以後いくら待ってもこの二問は分かれない。

**極限。** 各席は局所和の向きに少なくとも角差の三分の一だけ動く。これは上の偏微分の下限から従う。全体の最小角を m として、近傍の角 a に対し、局所和の角は m から少なくとも (cos 40°)(a−m)/3 離れる。和の m に垂直な成分を取り、和の長さが3以下であることを使えばよい。従ってある席が m から離れた分の少なくとも (cos 40°)/9 倍が、次の拍に自席と両隣へ伝わる。最大角の席から三拍で全席に届くので、角度幅は三拍ごとに一定比以下に縮む。極限では全方向がそろい、外点は重なる。表の後も有限精度で読み分け続けられるとは言えない。

## English proof in brief

The preparation and probe both use the simultaneous update above. Start at angles (19, −17, 9, −3, 5, −13) in degrees. At a given preparation tick replace site i in a copy with any unit vector x. At distance two on either side, the sole path of length two runs through the neighbor on that side. Write C for the sum of that neighbor and the receiver before insertion. The first hop sees C+x. The derivative of h above is positive. Prepared angles stay within ±20°, so the first hop lies within ±52.2°. At the second hop the other two terms sum to a fixed K within ±20°. The derivative of the argument with respect to v is positive since the angular separation is below 72.2°. Thus one side treats two distinct probes as equal exactly when they are the two intersections of a secant through −C with the unit circle.

Each side has blind pairs. If the exterior points coincide they share all of them. Otherwise the only possible common secant is the line through both exterior points. Its distance D from the origin is below one exactly when there is a shared pair. Tangency is injective. The script bounds the sign of the squared numerator minus the squared denominator using outward-rounded integer intervals. All reported signs are strict. The linearized preparation preserves the sum of two- and three-periodic angle patterns, keeping both exterior points on the same ray. The measured change requires the nonlinear evolution in this comparison. Exact joint identification need not survive finite resolution. At consensus the exterior points coincide again.
