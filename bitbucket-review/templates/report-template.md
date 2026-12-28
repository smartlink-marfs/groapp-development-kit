# Template laporan Bitbucket PR Review

Simpan di `reports/bitbucket-pr-review/<repo>-pr-<id>-<YYYY-MM-DD>.md` pada root repo tempat review dijalankan. Ganti semua placeholder dengan nilai aktual. Hapus field yang memang tidak berlaku; jangan mengarang data.

```markdown
# Bitbucket PR Review — {workspace}/{repository} #{pr_id}

- **Pull request:** {pr_url}
- **Reviewed at:** {ISO-8601 timestamp}
- **Retrieval:** {COMPLETE | INCOMPLETE — jelaskan halaman/data yang hilang}

## Summary

| Verdict/category       |   Count |
| ---------------------- | ------: |
| VALID                  | {count} |
| INVALID                | {count} |
| AMBIGUOUS              | {count} |
| Suggestion only        | {count} |
| Deleted (not assessed) | {count} |

Severity `VALID`: Critical {count}, High {count}, Medium {count}, Low {count}.

{Ringkasan singkat isu berdampak tertinggi, atau "Tidak ditemukan defect terverifikasi."}

## Findings

### {VALID | INVALID | AMBIGUOUS | Suggestion only} — {judul singkat}

- **Comment ID:** {ID stabil}
- **Comment:**
  > {content.raw persis, termasuk line break; atau UNAVAILABLE}
- **Assessment:** {alasan singkat; `path:Lx-Ly` sebagai bukti, wajib untuk INVALID}
- **Fix / clarification:** {fix minimal, ringkasan perubahan bila sudah diterapkan, atau pertanyaan klarifikasi; hapus bila tidak berlaku}
- **Severity / effort:** {Critical|High|Medium|Low} / {Low|High}; atau N/A
- **Fix status:** {NOT_STARTED | IN_PROGRESS | FIXED | VERIFIED | NOT_FIXED | N/A}
- **Changed files/lines:** {`path:Lx-Ly`, atau N/A}
- **Reply / resolution:** {NOT_SENT | SENT — reply ID} / {NOT_RESOLVED | RESOLVED | UNKNOWN}

## Limitations

- {Commit/konteks tidak tersedia, pagination gagal, atau "Tidak ada."}
```

Catatan untuk penulis laporan:

- Jangan memasukkan draft reply, hasil unit test, atau commit hash.
- Teks komentar disalin apa adanya; jangan diterjemahkan, diringkas, atau diparafrasekan.
- Setiap tahap lanjutan memperbarui file yang sama.
