/* Rays against triangles: the compiled half of rays.py, which says what it is for.
   A tree of boxes, each cut in two where both halves together take least time to search. Three rows of cuts are then folded into one knot with eight
   branches, and eight triangles make a leaf, because a processor looks at eight of them as fast as at one: that is what a Row is, eight numbers at a time. */
#include <math.h>
#include <stdlib.h>
#include <string.h>

#define BINS 16
#define WIDE 8
#define DEEP 48          /* below this many cuts a box is simply halved, so that no branch outgrows the list of knots still to search */
#define EDGE 1e-6f
#define TOUCH 2e-5f          /* a look that begins on a face, give or take this, is stopped by it if it goes in, and not if it goes out */

typedef struct { float low[3], high[3]; int first, count; } Box;          /* count 0: its halves are the boxes first and first + 1 */
typedef float Row __attribute__((vector_size(4 * WIDE)));
typedef int Flags __attribute__((vector_size(4 * WIDE)));          /* what a comparison of two rows gives: all bits set where it holds */
typedef struct { Row low[3], high[3]; int to[WIDE]; } Knot;          /* to: the next knot, or the leaf -1 - to */
typedef struct { Row a[3], u[3], v[3]; int id[WIDE]; } Leaf;
typedef struct { float low[3], high[3], mid[3]; int id; } Item;
typedef struct { Knot *knots; Leaf *leaves; } Tree;
typedef struct { int box, first, count, depth; } Job;

static void grow_by(float *low, float *high, const float *l, const float *h)
{
    for (int k = 0; k < 3; k++) {
        if (l[k] < low[k]) low[k] = l[k];
        if (h[k] > high[k]) high[k] = h[k];
    }
}

static void empty(float *low, float *high)
{
    for (int k = 0; k < 3; k++) low[k] = 1e30f, high[k] = -1e30f;
}

static float skin(const float *low, const float *high)
{
    float x = high[0] - low[0], y = high[1] - low[1], z = high[2] - low[2];
    return x < 0 ? 0 : x * y + y * z + z * x;
}

static int bin_of(float v, float low, float high)
{
    int k = (int)((v - low) / (high - low) * BINS);
    return k < 0 ? 0 : k >= BINS ? BINS - 1 : k;
}

/* What it costs to cut along one axis at the best of the places between the bins, and where that is. */
static float price(const Item *items, int count, int axis, float low, float high, int *at)
{
    float l[BINS][3], h[BINS][3], left[BINS], sl[3], sh[3], best = 1e30f;
    int n[BINS] = {0}, had = 0;
    for (int k = 0; k < BINS; k++) empty(l[k], h[k]);
    for (int i = 0; i < count; i++) {
        int k = bin_of(items[i].mid[axis], low, high);
        n[k]++, grow_by(l[k], h[k], items[i].low, items[i].high);
    }
    empty(sl, sh);
    for (int k = 0; k < BINS - 1; k++) grow_by(sl, sh, l[k], h[k]), had += n[k], left[k] = skin(sl, sh) * had;
    empty(sl, sh), had = 0;
    for (int k = BINS - 1; k > 0; k--) {
        grow_by(sl, sh, l[k], h[k]), had += n[k];
        float cost = left[k - 1] + skin(sl, sh) * had;
        if (had && had < count && cost < best) best = cost, *at = k;
    }
    return best;
}

/* Sorts the items of a box into two halves and says how many go into the first. */
static int cut(Item *items, int count, int depth)
{
    float low[3], high[3], best = 1e30f;
    int axis = -1, at = 0, a = 0, b = count;
    empty(low, high);
    for (int i = 0; i < count; i++) grow_by(low, high, items[i].mid, items[i].mid);
    for (int k = 0; k < 3 && depth < DEEP; k++) {
        int here = 0;
        float cost = high[k] - low[k] > 1e-6f ? price(items, count, k, low[k], high[k], &here) : 1e30f;
        if (cost < best) best = cost, axis = k, at = here;
    }
    if (axis < 0) return count / 2;
    while (a < b) {
        if (bin_of(items[a].mid[axis], low[axis], high[axis]) < at) { a++; continue; }
        Item swap = items[a];
        items[a] = items[--b], items[b] = swap;
    }
    return a;
}

static Item *items_of(const float *p, const int *corners, int count)
{
    Item *items = malloc(sizeof(Item) * count);
    for (int i = 0; i < count; i++) {
        Item *it = items + i;
        it->id = i, empty(it->low, it->high);
        for (int j = 0; j < 3; j++) grow_by(it->low, it->high, p + 3 * corners[3 * i + j], p + 3 * corners[3 * i + j]);
        for (int k = 0; k < 3; k++) it->mid[k] = (it->low[k] + it->high[k]) * .5f, it->low[k] -= 2 * TOUCH, it->high[k] += 2 * TOUCH;
    }
    return items;
}

/* Cuts all there is into boxes, the last of them with no more than a leaf holds. Sorts the items to match, and returns the boxes. */
static Box *boxes_of(Item *items, int count)
{
    Box *boxes = malloc(sizeof(Box) * (2 * (size_t)count + 1));
    Job *jobs = malloc(sizeof(Job) * (count + 2));
    int used = 1, left = 1;
    jobs[0] = (Job){0, 0, count, 0};
    while (left) {
        Job job = jobs[--left];
        Box *box = boxes + job.box;
        empty(box->low, box->high);
        for (int i = job.first; i < job.first + job.count; i++) grow_by(box->low, box->high, items[i].low, items[i].high);
        box->first = job.first, box->count = job.count;
        if (job.count <= WIDE) continue;
        int first = cut(items + job.first, job.count, job.depth);
        box->first = used, box->count = 0, used += 2;
        jobs[left++] = (Job){box->first, job.first, first, job.depth + 1};
        jobs[left++] = (Job){box->first + 1, job.first + first, job.count - first, job.depth + 1};
    }
    free(jobs);
    return boxes;
}

static void fill(Leaf *leaf, const Box *box, const Item *items, const float *p, const int *corners)
{
    memset(leaf, 0, sizeof(Leaf));          /* a place left empty is a triangle without size, which nothing meets */
    for (int i = 0; i < box->count; i++) {
        int id = leaf->id[i] = items[box->first + i].id;
        const float *a = p + 3 * corners[3 * id], *b = p + 3 * corners[3 * id + 1], *c = p + 3 * corners[3 * id + 2];
        for (int k = 0; k < 3; k++) leaf->a[k][i] = a[k], leaf->u[k][i] = b[k] - a[k], leaf->v[k][i] = c[k] - a[k];
    }
}

/* Opens the largest of some boxes again and again until there are eight, or only leaves. Returns how many there are. */
static int unfold(const Box *boxes, int *some)
{
    int many = 1;
    while (many < WIDE) {
        int most = -1;
        for (int i = 0; i < many; i++)
            if (!boxes[some[i]].count && (most < 0 || skin(boxes[some[i]].low, boxes[some[i]].high) > skin(boxes[some[most]].low, boxes[some[most]].high))) most = i;
        if (most < 0) break;
        some[many++] = boxes[some[most]].first + 1, some[most] = boxes[some[most]].first;
    }
    return many;
}

/* Plants the tree: p are points, corners the numbers of three of them for each triangle. */
Tree *grow(const float *p, const int *corners, int count)
{
    Tree *tree = malloc(sizeof(Tree));
    Item *items = items_of(p, corners, count);
    Box *boxes = boxes_of(items, count);
    int *from = malloc(sizeof(int) * ((size_t)count + 1)), knots = 1, leaves = 0;
    tree->knots = aligned_alloc(64, sizeof(Knot) * ((size_t)count / 2 + 2) / 64 * 64 + 64), tree->leaves = aligned_alloc(64, sizeof(Leaf) * ((size_t)count + 1) / 64 * 64 + 64);
    from[0] = 0;
    for (int at = 0; at < knots; at++) {
        Knot *knot = tree->knots + at;
        int some[WIDE] = {from[at]}, many = unfold(boxes, some);
        for (int i = 0; i < WIDE; i++) {
            const Box *box = boxes + some[i];
            for (int k = 0; k < 3; k++) knot->low[k][i] = i < many ? box->low[k] : 1e30f, knot->high[k][i] = i < many ? box->high[k] : -1e30f;
            if (i >= many) continue;
            if (box->count) fill(tree->leaves + leaves, box, items, p, corners), knot->to[i] = -1 - leaves++;
            else from[knots] = some[i], knot->to[i] = knots++;
        }
    }
    free(items), free(boxes), free(from);
    return tree;
}

void fell(Tree *tree)
{
    free(tree->knots), free(tree->leaves), free(tree);
}

static inline Row either(Flags first, Row a, Row b)
{
    return (Row)(((Flags)a & first) | ((Flags)b & ~first));
}

/* Which flags are up, one bit for each. */
static inline unsigned up(Flags flags)
{
#ifdef __AVX__
    return __builtin_ia32_movmskps256((Row)flags);
#else
    unsigned bits = 0;
    for (int i = 0; i < WIDE; i++) bits |= (flags[i] & 1u) << i;
    return bits;
#endif
}

/* How far along a ray each of a knot's boxes begins. Returns which of them it meets before far. */
static inline unsigned enter(const Knot *knot, const float *at, const float *over, float far, Row *out)
{
    Row t0 = {0}, t1 = t0 + far;
    for (int k = 0; k < 3; k++) {
        Row a = ((over[k] < 0 ? knot->high[k] : knot->low[k]) - at[k]) * over[k], c = ((over[k] < 0 ? knot->low[k] : knot->high[k]) - at[k]) * over[k];
        t0 = either(a > t0, a, t0), t1 = either(c < t1, c, t1);
    }
    *out = t0;
    return up((t0 <= t1 * 1.000001f) & (t0 < far));
}

/* How far along a ray it meets each triangle of a leaf, from either side. Returns which of them it meets before far. */
static inline unsigned meet(const Leaf *t, const float *at, const float *way, float far, Row *out)
{
    const Row *u = t->u, *v = t->v, none = {0};
    Row sx = at[0] - t->a[0], sy = at[1] - t->a[1], sz = at[2] - t->a[2];
    Row px = way[1] * v[2] - way[2] * v[1], py = way[2] * v[0] - way[0] * v[2], pz = way[0] * v[1] - way[1] * v[0];          /* way x v */
    Row qx = sy * u[2] - sz * u[1], qy = sz * u[0] - sx * u[2], qz = sx * u[1] - sy * u[0];          /* s x u */
    Row whole = u[0] * px + u[1] * py + u[2] * pz;          /* 0 for a triangle seen on edge: then the next three are no numbers, and it is missed */
    Row b = (sx * px + sy * py + sz * pz) / whole, c = (way[0] * qx + way[1] * qy + way[2] * qz) / whole, k = (v[0] * qx + v[1] * qy + v[2] * qz) / whole;
    Flags hit = (b >= -EDGE) & (c >= -EDGE) & (b + c <= 1 + EDGE) & (k > either(whole > 0, none - TOUCH, none + TOUCH)) & (k < far);
    *out = either(k > 0, k, none);
    return up(hit);
}

/* The nearest of the triangles in one leaf. */
static inline float search(const Leaf *leaf, const float *at, const float *way, float best, int *who)
{
    Row far;
    for (unsigned left = meet(leaf, at, way, best, &far); left; left &= left - 1) {
        int i = __builtin_ctz(left);
        if (far[i] < best) best = far[i], *who = leaf->id[i];
    }
    return best;
}

/* Puts the branches of a knot that a ray runs into on the list of those still to search, the nearest one last, so that it comes first. */
static inline int open_up(const Knot *knot, const float *at, const float *over, float best, int *todo, float *from, int left)
{
    Row far;
    int first = left;
    for (unsigned met = enter(knot, at, over, best, &far); met; met &= met - 1) {
        int i = __builtin_ctz(met), k = left++;
        float here = far[i];
        for (; k > first && from[k - 1] < here; k--) from[k] = from[k - 1], todo[k] = todo[k - 1];
        from[k] = here, todo[k] = knot->to[i];
    }
    return left;
}

static float first_hit(const Tree *tree, const float *at, const float *way, float far, int *who)
{
    int todo[512], left = 1;
    float from[512], over[3], best = far;
    for (int k = 0; k < 3; k++) over[k] = 1 / (fabsf(way[k]) > 1e-9f ? way[k] : 1e-9f);
    *who = -1, todo[0] = 0, from[0] = 0;
    while (left) {
        if (from[--left] >= best) continue;
        int next = todo[left];
        if (next < 0) best = search(tree->leaves - 1 - next, at, way, best, who);
        else left = open_up(tree->knots + next, at, over, best, todo, from, left);
    }
    return *who < 0 ? INFINITY : best;
}

/* From each of many places a bunch of looks: how far each one goes, and the triangle it meets, -1 for none. */
void cast(const Tree *tree, long places, long each, const float *at, const float *ways, float far, float *out, int *who)
{
    for (long k = 0; k < places * each; k++) out[k] = first_hit(tree, at + 3 * (k / each), ways + 3 * k, far, who + k);
}

/* All the triangles that looks run through within far, from either side and in no order: up to most numbers for each look, -1 in the places left over. */
void through(const Tree *tree, long looks, const float *at, const float *ways, float far, int most, int *out)
{
    for (long k = 0; k < looks; k++, at += 3, ways += 3, out += most) {
        int todo[512], left = 1, found = 0;
        float from[512], over[3];
        Row here;
        for (int i = 0; i < 3; i++) over[i] = 1 / (fabsf(ways[i]) > 1e-9f ? ways[i] : 1e-9f);
        todo[0] = 0;
        while (left) {
            int next = todo[--left];
            if (next >= 0) { left = open_up(tree->knots + next, at, over, far, todo, from, left); continue; }
            const Leaf *leaf = tree->leaves - 1 - next;
            for (unsigned met = meet(leaf, at, ways, far, &here); met && found < most; met &= met - 1) out[found++] = leaf->id[__builtin_ctz(met)];
        }
        while (found < most) out[found++] = -1;
    }
}
