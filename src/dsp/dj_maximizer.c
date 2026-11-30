#include "dj_maximizer.h"
#include <string.h>

#define SMOOTH_MS 10.0f

static double coef_ms(float fs, float ms) { return ms <= 0.0f ? 1.0 : 1.0 - exp(-1.0 / (0.001 * (double)ms * (double)fs)); }

void dj_max_init(dj_maximizer_t *m, float fs)
{
    memset(m, 0, sizeof *m);
    m->fs = fs;
    dj_smooth_init(&m->mk, fs, SMOOTH_MS, 1.0f);
    dj_smooth_init(&m->out, fs, SMOOTH_MS, 1.0f);
    dj_smooth_init(&m->on_mix, fs, DJ_MAX_SWITCH_MS, 1.0f);
    m->on = 1;
    m->hold_len = (int)(0.001f * DJ_MAX_HOLD_MS * fs / 2.0f);
    if (m->hold_len < 1) m->hold_len = 1;
    dj_max_set(m, 0.0f, 0.05f, 100.0f, 0.0f);
    dj_max_reset(m);
}

void dj_max_set(dj_maximizer_t *m, float thr_db, float attack_ms, float release_ms, float out_db)
{
    thr_db = dj_clampf(thr_db, -60.0f, 0.0f);
    out_db = dj_clampf(out_db, -200.0f, 0.0f);        /* the output can only lower the ceiling */
    dj_smooth_set(&m->mk, dj_db_to_lin(-thr_db));
    dj_smooth_set(&m->out, dj_db_to_lin(out_db));
    m->att_a = coef_ms(m->fs, dj_clampf(attack_ms, 0.005f, 100.0f));
    m->rel_a = coef_ms(m->fs, dj_clampf(release_ms, 1.0f, 10000.0f));
}

void dj_max_reset(dj_maximizer_t *m)
{
    m->mk.v = m->mk.t;
    m->out.v = m->out.t;
    m->on_mix.v = m->on_mix.t;
    m->g = 1.0f;
    m->hold[0] = m->hold[1] = 1.0;
    m->hold_n = 0;
    m->in_pk[0] = m->in_pk[1] = 0.0f;
    m->g_min = 1.0f;
}


void dj_max_set_on(dj_maximizer_t *m, int on) { m->on = on ? 1 : 0; dj_smooth_set(&m->on_mix, (float)m->on); }

void dj_max_process(dj_maximizer_t *m, float *l, float *r, int n)
{
    if (!m->on && dj_smooth_settled(&m->on_mix)) {    /* off: the output trim alone; the limiter at rest, nothing to meter */
        for (int i = 0; i < n; i++) { float o = dj_smooth_next(&m->out); l[i] *= o; r[i] *= o; }
        m->g = 1.0; m->g_min = 1.0; m->in_pk[0] = m->in_pk[1] = 0.0f;
        m->hold[0] = m->hold[1] = 1.0; m->hold_n = 0;
        return;
    }
    for (int i = 0; i < n; i++) {
        float mk = dj_smooth_next(&m->mk);
        float a = l[i] * mk, b = r[i] * mk;
        if (a != a) a = 0.0f;                         /* NaN in: silence out, never a stuck gain */
        if (b != b) b = 0.0f;
        float pa = fabsf(a), pb = fabsf(b);
        if (pa > m->in_pk[0]) m->in_pk[0] = pa;
        if (pb > m->in_pk[1]) m->in_pk[1] = pb;

        float pk = pa > pb ? pa : pb;                 /* linked detector */
        double need = pk > 1.0f ? 1.0 / (double)pk : 1.0;   /* the gain that puts this peak exactly on the ceiling */
        /* (2.2.6) the deepest need of the last DJ_MAX_HOLD_MS (a sliding minimum: this half and the one before) */
        if (need < m->hold[1]) m->hold[1] = need;
        if (++m->hold_n >= m->hold_len) { m->hold[0] = m->hold[1]; m->hold[1] = 1.0; m->hold_n = 0; }
        double target = m->hold[0] < m->hold[1] ? m->hold[0] : m->hold[1];
        if (target < m->g) m->g += m->att_a * (target - m->g);
        else { m->g += m->rel_a * (target - m->g); if (target == 1.0 && m->g > 1.0 - 1e-7) m->g = 1.0; }   /* settle EXACTLY */
        if (m->g < m->g_min) m->g_min = m->g;

        float g = (float)m->g;
        float ya = a * g, yb = b * g;
        ya = ya > 1.0f ? 1.0f : ya < -1.0f ? -1.0f : ya;       /* the ceiling: 0 dBFS, always */
        yb = yb > 1.0f ? 1.0f : yb < -1.0f ? -1.0f : yb;
        float e = dj_smooth_next(&m->on_mix);
        if (e < 1.0f) { ya = l[i] + e * (ya - l[i]); yb = r[i] + e * (yb - r[i]); }   /* ON/OFF: toward the sound going in */
        float o = dj_smooth_next(&m->out);
        l[i] = ya * o;
        r[i] = yb * o;
    }
}

void dj_max_take_stats(dj_maximizer_t *m, float *in_pk_l, float *in_pk_r, float *gr_db)
{
    *in_pk_l = m->in_pk[0];
    *in_pk_r = m->in_pk[1];
    *gr_db = m->g_min >= 1.0 ? 0.0f : -dj_lin_to_db((float)m->g_min);
    m->in_pk[0] = m->in_pk[1] = 0.0f;
    m->g_min = m->g;                                  /* the next block starts from where the gain is NOW */
}
