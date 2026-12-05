/* Cue policy: the V0 tests (unchanged), kinds, holes, episodes, track mode */
#include "json.h"
#include "v0_fixtures.h"

/* ---- V0 tests, as they were in test_main.c ---- */

static void test_cue_volume_ramps(void)
{
	struct cue c;
	struct geofence_result r = {.state = GEOFENCE_WARNING};
	struct cue_command cmd;

	cue_init(&c, &CUE_CFG);

	r.margin_m = 4.9;
	cmd = cue_update(&c, &r, 5.0, 0);
	CHECK(cmd.active && cmd.volume == 1 && cmd.freq_hz == 2730);

	r.margin_m = 0.1;
	cmd = cue_update(&c, &r, 5.0, 1000);
	CHECK(cmd.active && cmd.volume == 3);

	r.margin_m = 0.0;
	cmd = cue_update(&c, &r, 5.0, 2000);
	CHECK(cmd.volume == 4);

	r.state = GEOFENCE_INSIDE;
	cmd = cue_update(&c, &r, 5.0, 3000);
	CHECK(!cmd.active);
}

static void test_cue_rest_after_max_active(void)
{
	struct cue c;
	struct geofence_result r = {.state = GEOFENCE_WARNING, .margin_m = 2};
	struct cue_command cmd;

	cue_init(&c, &CUE_CFG);
	CHECK(cue_update(&c, &r, 5.0, 0).active);
	CHECK(cue_update(&c, &r, 5.0, 19000).active);

	cmd = cue_update(&c, &r, 5.0, 20000);
	CHECK(!cmd.active);
	CHECK(!cue_update(&c, &r, 5.0, 49000).active);
	CHECK(cue_update(&c, &r, 5.0, 50000).active);
}

static void test_cue_outside_times_out(void)
{
	struct cue c;
	struct geofence_result r = {.state = GEOFENCE_OUTSIDE, .margin_m = -3};
	struct cue_command cmd;

	struct geofence_result in = {.state = GEOFENCE_INSIDE, .margin_m = 20};

	cue_init(&c, &CUE_CFG);
	CHECK(!cue_update(&c, &in, 5.0, 0).active);
	cmd = cue_update(&c, &r, 5.0, 1000);
	CHECK(cmd.active && cmd.freq_hz == 1000 && cmd.volume == 4);
	CHECK(cue_update(&c, &r, 5.0, 10000).active);
	CHECK(!cue_update(&c, &r, 5.0, 11000).active);
	CHECK(!cue_update(&c, &r, 5.0, 60000).active);
}

static void test_cue_only_a_crossing(void)
{
	struct geofence gf;
	struct cue c;
	struct cue_command cmd;
	enum geofence_state st;
	int64_t t = 0;

	/* A new boundary that leaves the animal outside: silent, state outside */
	make_square(&gf);
	cue_init(&c, &CUE_CFG);
	for (; t < 60000; t += 1000) {
		cmd = step(&gf, &c, at(50, -20), t, &st);
		CHECK(!cmd.active && st == GEOFENCE_OUTSIDE);
	}

	/* Walks in through the warning zone: still silent, then arms inside */
	CHECK(!step(&gf, &c, at(50, -2), t += 1000, &st).active);
	CHECK(!step(&gf, &c, at(50, 2), t += 1000, &st).active && st == GEOFENCE_WARNING);
	CHECK(!step(&gf, &c, at(50, 4), t += 1000, &st).active && st == GEOFENCE_WARNING);
	CHECK(!c.armed);
	CHECK(!step(&gf, &c, at(50, 20), t += 1000, &st).active && st == GEOFENCE_INSIDE);
	CHECK(c.armed);

	/* Armed: the warning zone cues, and crossing out cues for 10 s */
	cmd = step(&gf, &c, at(50, 3), t += 1000, &st);
	CHECK(cmd.active && cmd.freq_hz == CUE_CFG.warn_freq_hz);
	cmd = step(&gf, &c, at(50, -1), t += 1000, &st);
	CHECK(cmd.active && cmd.freq_hz == CUE_CFG.outside_freq_hz && st == GEOFENCE_OUTSIDE);
	CHECK(step(&gf, &c, at(50, -3), t + 9000, &st).active);
	CHECK(!step(&gf, &c, at(50, -3), t + 10000, &st).active);
	t += 10000;

	/* Coming back in after the crossing: no warning cues on the way in */
	CHECK(!step(&gf, &c, at(50, 2), t += 1000, &st).active && st == GEOFENCE_WARNING);
	CHECK(!step(&gf, &c, at(50, 4), t += 1000, &st).active);
	/* Then outside again without arming: not a crossing */
	CHECK(!step(&gf, &c, at(50, -2), t += 1000, &st).active);
}

static void test_cue_rearm_on_new_boundary(void)
{
	struct geofence gf;
	struct cue c;
	struct cue_command cmd;
	enum geofence_state st;
	struct geo_point moved[] = {at(0, 30), at(100, 30), at(100, 130), at(0, 130)};

	make_square(&gf);
	cue_init(&c, &CUE_CFG);
	CHECK(!step(&gf, &c, at(50, 50), 0, &st).active && c.armed);

	/* A new boundary puts the animal in its warning zone: cued at once */
	CHECK(geofence_init(&gf, &CFG, moved, 4, 2) == 0);
	cue_rearm(&c);
	CHECK(!c.armed);
	cmd = step(&gf, &c, at(50, 33), 1000, &st);
	CHECK(cmd.active && st == GEOFENCE_WARNING && cmd.freq_hz == CUE_CFG.warn_freq_hz);

	/* A new boundary that leaves it outside: no crossing, no cue */
	struct geo_point away[] = {at(0, 60), at(100, 60), at(100, 160), at(0, 160)};

	CHECK(geofence_init(&gf, &CFG, away, 4, 3) == 0);
	cue_rearm(&c);
	CHECK(!step(&gf, &c, at(50, 33), 2000, &st).active && st == GEOFENCE_OUTSIDE);
	CHECK(!step(&gf, &c, at(50, 40), 3000, &st).active);
}

/* ---- Protocol v1 ---- */

static bool take(struct cue *c, struct episode *e)
{
	bool got = cue_take_episode(c, e);
	struct episode more;

	/* Exactly one */
	CHECK(got && !cue_take_episode(c, &more));
	return got;
}

static void test_cues_carry_their_kind(void)
{
	struct geofence gf;
	struct cue c;
	struct cue_command cmd;
	enum geofence_state st;

	make_square(&gf);
	cue_init(&c, &CUE_CFG);
	step(&gf, &c, at(50, 50), 0, &st);
	cmd = step(&gf, &c, at(50, 3), 1000, &st);
	CHECK(cmd.kind == CUE_WARN);
	cmd = step(&gf, &c, at(50, -2), 2000, &st);
	CHECK(cmd.kind == CUE_OUTSIDE);
	cmd = step(&gf, &c, at(50, -2), 30000, &st);
	CHECK(!cmd.active && cmd.kind == CUE_NONE);
	CHECK(strcmp(cue_kind_str(CUE_OUTSIDE), "outside") == 0);
	CHECK(strcmp(episode_outcome_str(EPISODE_BOUNDARY_CHANGED), "boundary_changed") == 0);
}

static void test_episode_turned_back(void)
{
	struct geofence gf;
	struct cue c;
	struct episode e;
	enum geofence_state st;

	make_square(&gf);
	cue_init(&c, &CUE_CFG);
	step(&gf, &c, at(50, 50), 0, &st);
	step(&gf, &c, at(50, 4), 1000, &st);
	step(&gf, &c, at(50, 1.5), 2000, &st);
	step(&gf, &c, at(50, 3), 3000, &st);
	CHECK(!cue_take_episode(&c, &e)); /* Still running */
	step(&gf, &c, at(50, 20), 4000, &st);
	CHECK(take(&c, &e));
	CHECK(e.start == 1000 && e.end == 4000 && e.cues == 3 && e.ring == 0 &&
	      e.outcome == EPISODE_TURNED_BACK);
	CHECK(e.max_level == 3);
	CHECK_NEAR(e.min_margin_m, 1.5, 0.05);
}

static void test_episode_crossed(void)
{
	struct geofence gf;
	struct cue c;
	struct episode e;
	struct cue_command cmd;
	enum geofence_state st;

	make_square(&gf);
	cue_init(&c, &CUE_CFG);
	step(&gf, &c, at(50, 50), 0, &st);
	step(&gf, &c, at(50, 2), 1000, &st);
	cmd = step(&gf, &c, at(50, -1.5), 2000, &st);
	CHECK(cmd.kind == CUE_OUTSIDE); /* The crossing is cued */
	CHECK(take(&c, &e));
	CHECK(e.cues == 1 && e.outcome == EPISODE_CROSSED && e.end == 2000);
	CHECK_NEAR(e.min_margin_m, -1.5, 0.05);
	/* The outside tone that follows is not a new episode */
	step(&gf, &c, at(50, -3), 3000, &st);
	CHECK(!cue_take_episode(&c, &e));
}

static void test_episode_rest(void)
{
	struct geofence gf;
	struct cue c;
	struct episode e;
	enum geofence_state st;

	make_square(&gf);
	cue_init(&c, &CUE_CFG);
	step(&gf, &c, at(50, 50), 0, &st);
	for (int64_t t = 1000; t <= 21000; t += 1000) {
		step(&gf, &c, at(50, 2.5), t, &st);
	}
	CHECK(take(&c, &e));
	CHECK(e.start == 1000 && e.end == 21000 && e.cues == 20 && e.outcome == EPISODE_REST);
	/* Silent while resting; cueing again after it starts a new episode */
	CHECK(!step(&gf, &c, at(50, 2.5), 30000, &st).active);
	CHECK(!step(&gf, &c, at(50, 2.5), 50000, &st).active);
	CHECK(!cue_take_episode(&c, &e));
	CHECK(step(&gf, &c, at(50, 2.5), 52000, &st).active);
	step(&gf, &c, at(50, 30), 53000, &st);
	CHECK(take(&c, &e) && e.outcome == EPISODE_TURNED_BACK);
}

static void test_episode_boundary_changed(void)
{
	struct geofence gf;
	struct cue c;
	struct episode e;
	enum geofence_state st;
	struct geo_point moved[] = {at(0, 30), at(100, 30), at(100, 130), at(0, 130)};

	make_square(&gf);
	cue_init(&c, &CUE_CFG);
	step(&gf, &c, at(50, 50), 0, &st);
	step(&gf, &c, at(50, 3), 1000, &st);
	CHECK(geofence_init(&gf, &CFG, moved, 4, 2) == 0);
	cue_rearm_at(&c, 1500);
	CHECK(take(&c, &e) && e.end == 1500 && e.outcome == EPISODE_BOUNDARY_CHANGED);
	/* cue_rearm() without a time ends one at the last fix */
	step(&gf, &c, at(50, 33), 2000, &st);
	cue_rearm(&c);
	CHECK(take(&c, &e) && e.start == 2000 && e.end == 2000 &&
	      e.outcome == EPISODE_BOUNDARY_CHANGED);
}

static void test_track_mode_is_silent(void)
{
	struct geofence gf;
	struct cue c;
	struct episode e;
	enum geofence_state st, states[7];
	const double n[] = {50, 3, 1, -2, -5, 3, 50};

	make_square(&gf);
	cue_init(&c, &CUE_CFG);
	cue_set_mode(&c, CUE_MODE_TRACK);
	for (int k = 0; k < 7; k++) {
		struct cue_command cmd = step(&gf, &c, at(50, n[k]), 1000 * k, &st);

		CHECK(!cmd.active && cmd.volume == 0 && cmd.kind == CUE_NONE); /* No sound */
		states[k] = st;
	}
	CHECK(!cue_take_episode(&c, &e)); /* No episodes */
	CHECK(states[3] == GEOFENCE_OUTSIDE); /* The fence still runs */
	/* Back to audio: armed by the last inside fix, so it cues again */
	cue_set_mode(&c, CUE_MODE_AUDIO);
	CHECK(step(&gf, &c, at(50, 3), 10000, &st).active);
}

static void test_walking_into_a_hole_is_a_crossing(void)
{
	const double r[][4] = {{0, 0, 100, 100}, {40, 40, 20, 20}};
	struct geofence gf;
	struct cue c;
	struct episode e;
	struct cue_command cmd;
	enum geofence_state st;

	CHECK(rect_fence(&gf, r, 2, 1) == 0);
	cue_init(&c, &CUE_CFG);
	step(&gf, &c, at(50, 20), 0, &st);
	cmd = step(&gf, &c, at(50, 37), 1000, &st);
	CHECK(cmd.kind == CUE_WARN); /* The warning zone runs along the hole */
	cmd = step(&gf, &c, at(50, 42), 2000, &st);
	CHECK(cmd.kind == CUE_OUTSIDE && st == GEOFENCE_OUTSIDE);
	CHECK(take(&c, &e) && e.ring == 1 && e.outcome == EPISODE_CROSSED);
	/* Outside tone for up to 10 s, then silence in the hole */
	CHECK(step(&gf, &c, at(50, 50), 11000, &st).active);
	CHECK(!step(&gf, &c, at(50, 50), 12000, &st).active && st == GEOFENCE_OUTSIDE);
}

static void test_a_hole_drawn_on_an_animal_stays_silent(void)
{
	const double plain[][4] = {{0, 0, 100, 100}};
	const double holed[][4] = {{0, 0, 100, 100}, {40, 40, 20, 20}};
	struct geofence gf;
	struct cue c;
	enum geofence_state st;
	int64_t t = 1000;
	const double walk[] = {50, 45, 41, 38, 36};

	CHECK(rect_fence(&gf, plain, 1, 1) == 0);
	cue_init(&c, &CUE_CFG);
	step(&gf, &c, at(50, 50), 0, &st);
	CHECK(c.armed);

	/* A new boundary with a hole on top of the animal */
	CHECK(rect_fence(&gf, holed, 2, 2) == 0);
	cue_rearm_at(&c, 500);
	for (int k = 0; k < 5; k++, t += 1000) {
		CHECK(!step(&gf, &c, at(50, walk[k]), t, &st).active); /* Silent while it walks out */
	}
	/* Clear of the warning zone: armed again */
	step(&gf, &c, at(50, 25), t, &st);
	CHECK(c.armed);
}

/* ---- Welfare ---- */

static bool take_welfare(struct cue *c, struct welfare_event *e)
{
	bool got = cue_take_welfare(c, e);
	struct welfare_event more;

	CHECK(got && !cue_take_welfare(c, &more));
	return got;
}

static void test_welfare_defaults_are_safe(void)
{
	struct cue c;
	struct cue_config cfg = CUE_CFG;

	cue_init(&c, &cfg);
	CHECK(c.cfg.max_outside_cues == 3);
	CHECK(c.cfg.escape_cycle_limit == 3);
	CHECK(c.cfg.escape_cycle_window_ms == 24u * 60u * 60u * 1000u);
	CHECK(cue_enforcement_active(&c));
	CHECK(strcmp(welfare_event_str(WELFARE_PULSE_CUTOFF), "pulse_cutoff") == 0);
}

static void test_pulse_cutoff_bounds_outside_cues(void)
{
	struct geofence gf;
	struct cue c;
	struct welfare_event w;
	struct cue_command cmd;
	enum geofence_state st;
	int64_t t = 0;

	make_square(&gf);
	cue_init(&c, &CUE_CFG);
	step(&gf, &c, at(50, 50), t, &st);

	/* Cross: first outside cue */
	cmd = step(&gf, &c, at(50, -2), t += 1000, &st);
	CHECK(cmd.active && cmd.kind == CUE_OUTSIDE && c.outside_cues == 1);
	CHECK(!cue_take_welfare(&c, &w));

	/* Second outside cue: still under budget */
	cmd = step(&gf, &c, at(50, -3), t += 1000, &st);
	CHECK(cmd.active && cmd.kind == CUE_OUTSIDE && c.outside_cues == 2);
	CHECK(!c.pulse_cutoff);
	CHECK(!cue_take_welfare(&c, &w));

	/* Third outside cue hits the budget and engages cutoff */
	cmd = step(&gf, &c, at(50, -4), t += 1000, &st);
	CHECK(cmd.active && cmd.kind == CUE_OUTSIDE && c.outside_cues == 3);
	CHECK(c.pulse_cutoff);
	CHECK(take_welfare(&c, &w) && w.kind == WELFARE_PULSE_CUTOFF && w.outside_cues == 3);

	/* Further outside fixes are silent until clear inside */
	CHECK(!step(&gf, &c, at(50, -5), t += 1000, &st).active);
	CHECK(!step(&gf, &c, at(50, -10), t += 5000, &st).active);

	/* Warning zone on the way back is still silent (unarmed) */
	CHECK(!step(&gf, &c, at(50, 2), t += 1000, &st).active);

	/* Clear inside: returned, armed again, cues resume on a new approach */
	CHECK(!step(&gf, &c, at(50, 20), t += 1000, &st).active);
	CHECK(c.armed && !c.pulse_cutoff);
	CHECK(take_welfare(&c, &w) && w.kind == WELFARE_RETURNED && w.escape_cycles == 1);
	cmd = step(&gf, &c, at(50, 2), t += 1000, &st);
	CHECK(cmd.active && cmd.kind == CUE_WARN);
}

static void test_auto_shutoff_after_repeated_escapes(void)
{
	struct geofence gf;
	struct cue c;
	struct welfare_event w;
	enum geofence_state st;
	int64_t t = 0;

	make_square(&gf);
	cue_init(&c, &CUE_CFG);

	for (int cycle = 1; cycle <= 3; cycle++) {
		step(&gf, &c, at(50, 50), t += 1000, &st);
		CHECK(c.armed);
		/* Cross and burn the outside budget */
		step(&gf, &c, at(50, -2), t += 1000, &st);
		step(&gf, &c, at(50, -3), t += 1000, &st);
		step(&gf, &c, at(50, -4), t += 1000, &st);
		while (cue_take_welfare(&c, &w)) {
			/* Drain pulse_cutoff from this crossing */
		}
		/* Return inside: completes the cycle */
		step(&gf, &c, at(50, 20), t += 1000, &st);
		CHECK(cue_take_welfare(&c, &w) && w.kind == WELFARE_RETURNED &&
		      w.escape_cycles == (uint8_t)cycle);
		if (cycle < 3) {
			CHECK(!c.enforcement_off && cue_enforcement_active(&c));
			CHECK(!cue_take_welfare(&c, &w));
		}
	}

	CHECK(c.enforcement_off && !cue_enforcement_active(&c));
	CHECK(take_welfare(&c, &w) && w.kind == WELFARE_AUTO_SHUTOFF && w.escape_cycles == 3);

	/* No more cues while shut off, even in the warning zone */
	CHECK(!step(&gf, &c, at(50, 2), t += 1000, &st).active);
	CHECK(!step(&gf, &c, at(50, -2), t += 1000, &st).active);

	/* A new boundary must NOT clear shut-off or reset the cycle count */
	uint8_t cycles_before = c.escape_cycles;

	cue_rearm_at(&c, t += 1000);
	CHECK(c.enforcement_off && !cue_enforcement_active(&c));
	CHECK(c.escape_cycles == cycles_before);
	CHECK(!cue_take_welfare(&c, &w));
	CHECK(!step(&gf, &c, at(50, 50), t += 1000, &st).active);
	CHECK(!c.armed);
	CHECK(!step(&gf, &c, at(50, 2), t += 1000, &st).active);

	/* Explicit caretaker clear resumes enforcement */
	cue_clear_shutoff_at(&c, t += 1000);
	CHECK(!c.enforcement_off && cue_enforcement_active(&c));
	CHECK(c.escape_cycles == 0);
	CHECK(take_welfare(&c, &w) && w.kind == WELFARE_ENFORCEMENT_RESUMED);
	step(&gf, &c, at(50, 50), t += 1000, &st);
	CHECK(c.armed);
	CHECK(step(&gf, &c, at(50, 2), t += 1000, &st).active);
}

static void test_boundary_does_not_reset_escape_counters(void)
{
	struct geofence gf;
	struct cue c;
	struct welfare_event w;
	enum geofence_state st;
	int64_t t = 0;
	struct cue_config cfg = CUE_CFG;

	cfg.escape_cycle_limit = 3;
	make_square(&gf);
	cue_init(&c, &cfg);

	/* Two escape cycles, then a fence move — counters must survive */
	for (int cycle = 1; cycle <= 2; cycle++) {
		step(&gf, &c, at(50, 50), t += 1000, &st);
		step(&gf, &c, at(50, -2), t += 1000, &st);
		step(&gf, &c, at(50, -3), t += 1000, &st);
		while (cue_take_welfare(&c, &w)) {
		}
		step(&gf, &c, at(50, 20), t += 1000, &st);
		CHECK(take_welfare(&c, &w) && w.kind == WELFARE_RETURNED &&
		      w.escape_cycles == (uint8_t)cycle);
	}
	CHECK(c.escape_cycles == 2 && !c.enforcement_off);

	cue_rearm_at(&c, t += 1000);
	CHECK(c.escape_cycles == 2 && !c.enforcement_off);
	CHECK(!cue_take_welfare(&c, &w));

	/* Third cycle after the fence move still trips shut-off */
	step(&gf, &c, at(50, 50), t += 1000, &st);
	CHECK(c.armed);
	step(&gf, &c, at(50, -2), t += 1000, &st);
	step(&gf, &c, at(50, -3), t += 1000, &st);
	while (cue_take_welfare(&c, &w)) {
	}
	step(&gf, &c, at(50, 20), t += 1000, &st);
	CHECK(cue_take_welfare(&c, &w) && w.kind == WELFARE_RETURNED && w.escape_cycles == 3);
	CHECK(c.enforcement_off);
	CHECK(take_welfare(&c, &w) && w.kind == WELFARE_AUTO_SHUTOFF && w.escape_cycles == 3);
}

static void test_escape_cycle_window_resets(void)
{
	struct geofence gf;
	struct cue c;
	struct welfare_event w;
	enum geofence_state st;
	int64_t t = 0;
	struct cue_config cfg = CUE_CFG;

	/* Short window so the test doesn't wait an hour */
	cfg.escape_cycle_window_ms = 10000;
	cfg.escape_cycle_limit = 2;
	make_square(&gf);
	cue_init(&c, &cfg);

	/* Cycle 1 */
	step(&gf, &c, at(50, 50), t, &st);
	step(&gf, &c, at(50, -2), t += 1000, &st);
	step(&gf, &c, at(50, -3), t += 1000, &st);
	while (cue_take_welfare(&c, &w)) {
	}
	step(&gf, &c, at(50, 20), t += 1000, &st);
	CHECK(take_welfare(&c, &w) && w.kind == WELFARE_RETURNED && w.escape_cycles == 1);

	/* After the window, the next cycle starts a fresh count */
	t += 11000;
	step(&gf, &c, at(50, 50), t, &st);
	step(&gf, &c, at(50, -2), t += 1000, &st);
	step(&gf, &c, at(50, -3), t += 1000, &st);
	while (cue_take_welfare(&c, &w)) {
	}
	step(&gf, &c, at(50, 20), t += 1000, &st);
	CHECK(take_welfare(&c, &w) && w.kind == WELFARE_RETURNED && w.escape_cycles == 1);
	CHECK(!c.enforcement_off);
}

static enum geofence_state state_of(const char *s, const char *name, size_t step_i)
{
	if (strcmp(s, "unknown") == 0) {
		return GEOFENCE_UNKNOWN;
	}
	if (strcmp(s, "inside") == 0) {
		return GEOFENCE_INSIDE;
	}
	if (strcmp(s, "warning") == 0) {
		return GEOFENCE_WARNING;
	}
	if (strcmp(s, "outside") == 0) {
		return GEOFENCE_OUTSIDE;
	}
	CHECK_CASE(false, name, "step %zu: unknown state '%s'", step_i, s);
	return GEOFENCE_UNKNOWN;
}

static void run_vector_case(const struct cue_config *cfg, const struct jval *k)
{
	struct cue c;
	const char *name = jstr(k, "name");
	double warn_m = jnum(k, "warn_m");
	const struct jval *steps = jget(k, "steps");
	const struct jval *expect = jget(k, "expect");

	CHECK_CASE(steps->n == expect->n, name, "steps (%zu) != expect (%zu)", steps->n, expect->n);
	cue_init(&c, cfg);

	for (size_t i = 0; i < steps->n; i++) {
		const struct jval *st = &steps->items[i];
		const struct jval *ex = &expect->items[i];
		const char *op = jstr(st, "op");
		struct cue_command cmd = {0};

		if (strcmp(op, "fix") == 0) {
			struct geofence_result r = {
				.state = state_of(jstr(st, "state"), name, i),
				.margin_m = jnum(st, "margin_m"),
				.nearest_ring = (int)jnum(st, "ring"),
			};

			cmd = cue_update(&c, &r, warn_m, (int64_t)jnum(st, "t_ms"));
		} else if (strcmp(op, "rearm") == 0) {
			cue_rearm_at(&c, (int64_t)jnum(st, "t_ms"));
		} else if (strcmp(op, "clear_shutoff") == 0) {
			cue_clear_shutoff_at(&c, (int64_t)jnum(st, "t_ms"));
		} else if (strcmp(op, "mode") == 0) {
			const char *m = jstr(st, "mode");

			if (strcmp(m, "audio") == 0) {
				cue_set_mode(&c, CUE_MODE_AUDIO);
			} else if (strcmp(m, "track") == 0) {
				cue_set_mode(&c, CUE_MODE_TRACK);
			} else {
				CHECK_CASE(false, name, "step %zu: unknown mode '%s'", i, m);
			}
		} else {
			CHECK_CASE(false, name, "step %zu: unknown op '%s'", i, op);
		}

		const struct jval *want_cue = jget(ex, "cue");

		if (want_cue->t == J_NULL) {
			CHECK_CASE(!cmd.active, name, "step %zu: expected no cue, got %s level %u",
				   i, cue_kind_str(cmd.kind), (unsigned)cmd.volume);
		} else {
			CHECK_CASE(cmd.active, name, "step %zu: expected cue %s level %u, got none",
				   i, jstr(want_cue, "kind"), (unsigned)jnum(want_cue, "level"));
			if (cmd.active) {
				CHECK_CASE(strcmp(cue_kind_str(cmd.kind),
						  jstr(want_cue, "kind")) == 0,
					   name, "step %zu: kind '%s', want '%s'", i,
					   cue_kind_str(cmd.kind), jstr(want_cue, "kind"));
				CHECK_CASE(cmd.volume == (uint8_t)jnum(want_cue, "level"), name,
					   "step %zu: level %u, want %u", i, (unsigned)cmd.volume,
					   (unsigned)jnum(want_cue, "level"));
			}
		}

		bool want_armed = jbool(ex, "armed");

		CHECK_CASE(c.armed == want_armed, name, "step %zu: armed %d, want %d", i,
			   (int)c.armed, (int)want_armed);

		const struct jval *want_eps = jget(ex, "episodes");
		struct episode got_eps[CUE_EPISODES_MAX];
		size_t n_eps = 0;

		while (n_eps < CUE_EPISODES_MAX && cue_take_episode(&c, &got_eps[n_eps])) {
			n_eps++;
		}
		CHECK_CASE(n_eps == want_eps->n, name, "step %zu: %zu episodes, want %zu", i,
			   n_eps, want_eps->n);
		for (size_t e = 0; e < n_eps && e < want_eps->n; e++) {
			const struct jval *we = &want_eps->items[e];
			const struct episode *ge = &got_eps[e];

			CHECK_CASE(ge->start == (int64_t)jnum(we, "start_ms"), name,
				   "step %zu ep %zu: start %lld", i, e, (long long)ge->start);
			CHECK_CASE(ge->end == (int64_t)jnum(we, "end_ms"), name,
				   "step %zu ep %zu: end %lld", i, e, (long long)ge->end);
			CHECK_CASE(ge->ring == (int)jnum(we, "ring"), name,
				   "step %zu ep %zu: ring %d", i, e, ge->ring);
			CHECK_CASE(ge->cues == (uint32_t)jnum(we, "cues"), name,
				   "step %zu ep %zu: cues %u", i, e, (unsigned)ge->cues);
			CHECK_CASE(ge->max_level == (uint8_t)jnum(we, "max_level"), name,
				   "step %zu ep %zu: max_level %u", i, e, (unsigned)ge->max_level);
			CHECK_CASE(fabs(ge->min_margin_m - jnum(we, "min_margin_m")) <= 1e-9, name,
				   "step %zu ep %zu: min_margin_m %g", i, e, ge->min_margin_m);
			CHECK_CASE(strcmp(episode_outcome_str(ge->outcome),
					  jstr(we, "outcome")) == 0,
				   name, "step %zu ep %zu: outcome '%s'", i, e,
				   episode_outcome_str(ge->outcome));
		}
	}
}

static void test_vectors(void)
{
	struct jval *f = json_load(VECTORS "/cue.json");
	const struct jval *jc = jget(f, "config");
	const struct jval *cases = jget(f, "cases");
	struct cue_config cfg = {
		.warn_freq_hz = (uint16_t)jnum(jc, "warn_freq_hz"),
		.outside_freq_hz = (uint16_t)jnum(jc, "outside_freq_hz"),
		.beep_ms = (uint16_t)jnum(jc, "beep_ms"),
		.max_active_ms = (uint32_t)jnum(jc, "max_active_ms"),
		.rest_ms = (uint32_t)jnum(jc, "rest_ms"),
		.outside_max_ms = (uint32_t)jnum(jc, "outside_max_ms"),
		.max_outside_cues = (uint8_t)jnum(jc, "max_outside_cues"),
		.escape_cycle_limit = (uint8_t)jnum(jc, "escape_cycle_limit"),
		.escape_cycle_window_ms = (uint32_t)jnum(jc, "escape_cycle_window_ms"),
	};

	for (size_t i = 0; i < cases->n; i++) {
		run_vector_case(&cfg, &cases->items[i]);
	}
	printf("%s: %zu cases\n", VECTORS "/cue.json", cases->n);
}

int main(void)
{
	test_cue_volume_ramps();
	test_cue_rest_after_max_active();
	test_cue_outside_times_out();
	test_cue_only_a_crossing();
	test_cue_rearm_on_new_boundary();
	test_cues_carry_their_kind();
	test_episode_turned_back();
	test_episode_crossed();
	test_episode_rest();
	test_episode_boundary_changed();
	test_track_mode_is_silent();
	test_walking_into_a_hole_is_a_crossing();
	test_a_hole_drawn_on_an_animal_stays_silent();
	test_welfare_defaults_are_safe();
	test_pulse_cutoff_bounds_outside_cues();
	test_auto_shutoff_after_repeated_escapes();
	test_boundary_does_not_reset_escape_counters();
	test_escape_cycle_window_resets();
	test_vectors();
	return test_done("cue");
}
