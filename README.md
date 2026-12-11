# 轧线留样站

采录站按点序保存一整卷厚度偏差。`Station(directory, initial)` 在空目录开班，`initial` 是65536个无符号16位值。已有目录用 `Station(directory)` 重开。每个目录同一时刻有一个采录站实例，其操作可以从多个线程发起。

`correct(first, values)` 签收一段连续更正并返回签收序号。`view()` 取得读点，读点的 `sample(i)` 返回一个原值，`median(lo, hi)` 返回指定闭区间的下中位数。`release(hook)` 办理交卷和本站压实。设备在实际写出并同步首个半扇区后通知 `hook('half')`，在新卡持久发布后、返回前通知 `hook('durable')`。不需通知时可直接调用 `release()`。

`take(path)` 领取已发布卡的独立文件副本。`inspect_card(path, lo, hi)` 返回 `(微米数, 实读扇区地址序列)`，无效选段抛出 `InvalidSpan`。读机每次单独启动，由带计数的设备提供整扇区读口。

在根目录运行 `python3 -B -m stripstore.demo` 可查看选段、签收、两种中断以及续办后的实际读数。`python3 -B -m stripstore.demo --check` 同时核对这些读数，业务偏差返回失败。`python3 -B -m unittest discover -s tests -v` 运行完整套件。运行时使用临时站库和实际卡文件，结束后回收。
