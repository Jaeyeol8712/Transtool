// Supabase trips 표의 data 칸은 2만 바이트까지만 받는다(표의 제약 trips_data_check. 2026-12-29 실제 표에 넣어 보며 잼: pg_column_size 2만).
// 넘으면 저장이 통째로 거절되므로, 저장하기 전에 크기를 재고 오래된 것부터 덜어 낸다. jb 는 표가 재는 크기보다 조금 크게 어림한다.
const te = new TextEncoder();
export const LIM = 19500;
export const jb = v => {
  if (typeof v === 'string') return te.encode(v).length;
  if (typeof v === 'number') return 19;
  if (!v || typeof v !== 'object') return 0;
  let n = 7;
  if (Array.isArray(v)) for (const x of v) n += 4 + jb(x); else for (const k of Object.keys(v)) n += 8 + te.encode(k).length + jb(v[k]);
  return n;
};
