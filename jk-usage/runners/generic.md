# Runner adapter: generic / manual

Untuk runner yang tidak mengekspos counter token, atau operator memilih input manual.

## Cara

1. Setelah `start_session`, `open-timer` dengan `jk_session_id` itu.
2. Untuk tiap percakapan runner: kumpulkan counter **kumulatif** dari mana pun yang bisa dibuktikan (UI runner, log, laporan penyedia).
3. `bind-runner --task <T> --jk-session <S> --runner manual --runner-session <id-percakapan> --usage-json '<array>'`
4. Saat stop: `snapshot --task <T> --runner-session <id-percakapan> --usage-json '<array>'`, lalu `close-timer`, `stop_session`, `record-sent`.

## Aturan

- **Counter harus kumulatif.** Jika angka yang tersedia hanya per-request atau per-periode, jangan dijumlahkan sembarangan; tandai timer `partial` dan catat sumbernya.
- Angka yang tidak bisa dibuktikan tidak boleh dimasukkan. Lebih baik timer `partial` daripada total yang salah.
- Ringkasan JK menulis sumber angka: `manual` / `estimasi` / `tidak diekspos oleh runtime — tidak diestimasi`.
