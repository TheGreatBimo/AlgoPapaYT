from manim import *

example = [6,1,8,3,2,5,7,4]
example_perm = [1,4,3,7,5,0,6,2]
example_sorted = [1,2,3,4,5,6,7,8]

example1 = sorted(example[:len(example)//2])
example2 = sorted(example[len(example)//2:])

big_p = []
inverse = {}

def prep_perm(given, targ):
    global inverse, big_p
    inverse = {x: i for i, x in enumerate(given)}
    big_p = targ
    return inverse

# [a[i] for i in sorted(a)], a - inverse {}

def sort_perm(a):
    order = sorted(range(len(a)),key=a.__getitem__)
    ranks = [0] * len(a)
    for r, i in enumerate(order):
        ranks[i] = r
    return ranks

def key_perm(n):
    return big_p[inverse[n]]

def get_height(a):
    return a.height

def bar_array(array, sl):
    a = VGroup()
    for i in array:
        a.add(Rectangle(width = sl, height = i*sl).set_stroke(color=WHITE,opacity=1).set_fill(color=WHITE,opacity=1))
    return a

class ArrayGroup(VGroup):
    def ArrayGroupItem(self, i):
        a = VGroup() # don't touch

        box = Square(side_length = 1)
        box.set_stroke(WHITE,opacity=1)
        box.set_fill(BLACK,opacity=1-int(self.transparent))

        num = Text(f"{i}", font="Consolas")
        num.move_to(box)

        a.add(box,num)
        a.scale(self.side_length)
        return a

    def __getitem__(self, key):
        if isinstance(key, slice):
            return ArrayGroup().add(*self.submobjects[key])
        return super().__getitem__(key)
    
    def set_highlight(self, color):
        for cell in self:
            cell[0].set_stroke(color)  # Border
            cell[1].set_color(color)   # Text
        return self
    
    def __init__(self, *args, side_length = 1, transparent = True):
        self.side_length = side_length
        self.transparent = transparent
        if len(args) == 1 and isinstance(args[0],list):
            super().__init__()
            array = args[0]
            for i in array:
                self.add(self.ArrayGroupItem(i))
        else:
            super().__init__(*args)
    def add(self, *args): # assume same type of cell
        if not args:
            return self
        if isinstance(args[0],VGroup):
            super().add(*args)
        else:
            super().add([self.ArrayGroupItem(i) for i in args])
        return self

def mak(a):
    return int(a[1].text)

def merge_perm_indices(a, b):
    n_a = len(a)
    n_b = len(b)

    n = n_a + n_b
    res = [0]*n
    i, j, t = 0, 0, 0
    while i < n_a and j < n_b:
        if mak(a[i]) < mak(b[j]):
            res[i] = t
            i+=1
        else:
            res[n_a+j] = t
            j+=1
        t+=1
    while i < n_a:
        res[i] = t
        i+=1
        t+=1
    while j < n_b:
        res[n_a+j] = t
        j+=1
        t+=1
    return res

def Text_Par(text,buff = 0.2, scale = 1, **kwargs):
    return VGroup(*[Text(i.strip(), **kwargs).scale(scale) for i in text.split('\n')]).arrange(DOWN,buff=0.2)

class MergeSortAnim(Scene):

    # Usable utils

    def ShiftPermute(self,arr, vector, indices, buff = 0, key = None, color = None):
        width = arr[0].get_width()
        point = arr[0].get_center() + vector
        res = []
        if color:
            res = [arr[i].animate.move_to(point+RIGHT*indices[i]*(width+buff)+UP*(arr[i].get_y()-arr[0].get_y())).set_color(color) for i in range(len(arr))]
        else:
            res = [arr[i].animate.move_to(point+RIGHT*indices[i]*(width+buff)+UP*(arr[i].get_y()-arr[0].get_y())) for i in range(len(arr))]

        if key:
            arr.submobjects.sort(key = key)
        return res

    def Gradient(self, mobjects, colorB, wave_length, run_time = 1, color_STAY = False):
        is_array = isinstance(mobjects, ArrayGroup)
        is_array_array = isinstance(mobjects[0], ArrayGroup)
        wv_in = (wave_length+1)//2 # 3 if 5 typa thing
        n = len(mobjects)

        L = 2*wv_in # length of the wave
        steps = n + L - 1
        dt = run_time/steps
        per_anim = L*dt
        r_f = smooth if color_STAY else there_and_back
        lag = 1/L


        if color_STAY:
            per_anim/=2
            lag*=2
        
        def anim_for(m):
            if is_array:
                return AnimationGroup(m[0].animate(rate_func = r_f).set_stroke(colorB),
                                      m[1].animate(rate_func = r_f).set_color(colorB),
                                      run_time = per_anim)
            if is_array_array:
                return AnimationGroup(m.animate(rate_func = r_f).set_highlight(colorB), run_time = per_anim)
            return AnimationGroup(m.animate(rate_func = r_f).set_color(colorB), run_time = per_anim)

        return LaggedStart(*[anim_for(mobjects[i]) for i in range(n)], lag_ratio= lag)

    def say(self, text, extra=0, wps=3, write_time=1.5):
        self.play(Write(text, run_time=write_time))
        self.read(text,extra=extra,wps=wps)

    def read(self, text, extra=0, wps=3):
        if isinstance(text, Text):
            count = len(text.original_text.split())
        elif isinstance(text, MathTex):  # covers Tex too
            count = len(text.tex_string.split())
        else:
            count = sum(len(i.original_text.split()) for i in text)
        self.wait(max(1, count / wps - 0.75) + extra)

    # Animation components

    def TwoPointers(self):
        n = len(example)
        sl = 0.8

        # Appearing
        a = ArrayGroup(example1,side_length=sl) # NEW OBJECT
        b = ArrayGroup(example2,side_length=sl) # NEW OBJECT

        a.arrange(RIGHT,buff=0)
        b.arrange(RIGHT,buff=0)

        n_a, n_b = len(a), len(b)

        a.move_to(ORIGIN)
        b.move_to(ORIGIN)

        a.shift(LEFT*3+UP*0.8)
        b.shift(RIGHT*3+UP*0.8)

        text1 = Text_Par("To merge two sorted arrays, we'll use a trick called two pointers",scale = 0.7)
        text1.to_edge(UP)

        self.say(text1,extra=1.5)

        self.play(FadeOut(text1),run_time = 0.5)

        text2 = Text("Suppose we have two sorted arrays that we want to merge").scale(0.7).to_edge(UP)

        self.play(Write(text2),FadeIn(a),FadeIn(b),run_time = 1.5)

        self.read(text2,extra=0.5)
        self.play(self.Gradient(a,PURE_GREEN,5,1.5),self.Gradient(b,PURE_GREEN,5,1.5),
                  [text2[i].animate(run_time = 1.5,rate_func = there_and_back).set_color(PURE_GREEN) for i in range(16,22)])
        self.wait(0.5)
        self.play(FadeOut(text2),run_time = 0.5)

        # Splitting
        
        next_pos = (LEFT*sl*(n-1)/2+DOWN*1.6)

        arrow_a = Arrow(start = ORIGIN, end = DOWN*sl, color = YELLOW, buff = 0) # NEW OBJECT
        arrow_b = Arrow(start = ORIGIN, end = DOWN*sl, color = BLUE, buff = 0) # NEW OBJECT

        arrow_c = Arrow(start = ORIGIN, end = DOWN*sl, color = WHITE, buff = 0)
        underscore = Line(start = ORIGIN, end = LEFT*sl, color = GRAY, buff = 0)

        arrow_a.next_to(a[0],UP,buff = 0.2)
        arrow_b.next_to(b[0],UP,buff = 0.2)
        arrow_c.move_to(next_pos+UP*(sl+0.2))
        underscore.move_to(next_pos+DOWN*sl/2)

        text3 = Text_Par("Each array gets a pointer (arrow) at its start",scale=0.7).to_edge(UP)
        self.play(Write(text3),FadeIn(arrow_a,arrow_b),run_time = 1.5)
        self.read(text3)
        jiggle_gap = 0.3
        jiggle_time = 0.25
        self.play(arrow_b.animate.shift(UP*jiggle_gap),run_time = jiggle_time)
        self.play(arrow_a.animate.shift(UP*jiggle_gap),arrow_b.animate.shift(DOWN*jiggle_gap),run_time=jiggle_time)
        self.play(arrow_b.animate.shift(UP*jiggle_gap),arrow_a.animate.shift(DOWN*jiggle_gap),run_time=jiggle_time)
        self.play(arrow_a.animate.shift(UP*jiggle_gap),arrow_b.animate.shift(DOWN*jiggle_gap),run_time=jiggle_time)
        self.play(arrow_a.animate.shift(DOWN*jiggle_gap),run_time=jiggle_time)
        self.wait(1)
        
        text4 = Text("We'll build the merged array down here").scale(0.7).next_to(text3,DOWN,buff = 0.2)
        self.play(Write(text4),FadeIn(arrow_c,underscore),run_time = 1.5)

        self.read(text4)
        # algorithm start

        i, j = 0, 0

        mvt = 0.75
        opc_inactive = 0.3

        ab = VGroup()
        tmp = None
        t = 0

        text5, text6 = None, None
        while i < n_a or j < n_b:
            to_move = None
            to_move_arr = None
            va = mak(a[i]) if i < n_a else None
            vb = mak(b[j]) if j < n_b else None
            if j == n_b or (i < n_a and mak(a[i]) < mak(b[j])):
                to_move = a[i]
                to_move_arr = arrow_a
                ab.add(a[i])
                i+=1
                just_emptied = arrow_a if i == n_a else None
            else:
                to_move = b[j]
                to_move_arr = arrow_b
                ab.add(b[j])
                j+=1
                just_emptied = arrow_b if j == n_b else None

            anims = AnimationGroup(to_move.animate.move_to(next_pos).set_color(PURE_GREEN),
                          to_move_arr.animate.shift(RIGHT*sl),
                          arrow_c.animate.shift(RIGHT*sl),
                          underscore.animate.shift(RIGHT*sl),
                          run_time = mvt)
            if t == 0:
                self.play(FadeOut(text3,text4),run_time = 0.5)
                text5 = Text_Par("Both arrays are sorted, so the smallest numbers are always under the arrows.\n" \
                "We just take the smaller of the two.",scale=0.6).to_edge(UP)
                self.say(text5)
            if t < 3:
                tmp = Text(f"{va} {'<' if va < vb else '>'} {vb}")
                tmp.next_to(text5,DOWN,buff=0.2)
                self.play(Write(tmp),run_time = 0.5)
                self.wait(0.5)
                self.play(to_move.animate(rate_func = there_and_back).set_color(PURE_GREEN),run_time = 0.5)
                self.wait(0.5)
            if t == 3:
                mvt = 0.5
            if t == 7:
                self.play(FadeOut(text5))
                text6 = Text_Par("Once one array is empty, the rest is already in order.",scale=0.7).to_edge(UP)
                self.say(text6)
            self.play(anims)
            if t < 3:
                self.play(FadeOut(tmp),run_time = 0.5)
            next_pos+=RIGHT*sl
            t+=1
            if just_emptied:
                self.play(just_emptied.animate.set_opacity(opc_inactive), run_time=0.25)
        self.play(arrow_c.animate.set_opacity(opc_inactive), run_time=0.25)
        self.wait(1)

        # algorithm finished
        self.play(FadeOut(arrow_a,arrow_b,arrow_c,underscore,text6), ab.animate.shift(UP*1.6).set_color(WHITE).scale(1.25),run_time = 0.5)

        text7 = Text_Par("We end up with a fully sorted array!\nEach number moved exactly once, so it's fast",scale=0.8).to_edge(UP)
        self.say(text7)

        self.play(self.Gradient(ab,PURE_GREEN,5))
        self.wait(1)

        self.play(FadeOut(text7,ab), run_time = 0.5)

        text8 = Text_Par("But where do we get these\n two sorted arrays in merge sort?").to_edge(UP)
        self.say(text8)

        ma = ArrayGroup([1]).shift(RIGHT+UP)
        mb = ArrayGroup([2]).shift(LEFT+UP)

        self.play(FadeIn(ma,mb),run_time = 0.5)
        self.wait(1)
        self.play(FadeOut(text8))

        text9 = Text_Par("Remember, arrays of length one are already sorted,\n so we can start by merging them",scale=0.8).to_edge(UP)
        self.say(text9)

        self.play(ma.animate.shift(DOWN+LEFT*1.5).set_color(PURE_GREEN),mb.animate.shift(DOWN+RIGHT*1.5).set_color(PURE_GREEN))
        self.wait(1)

        self.play(FadeOut(Group(*self.mobjects)), run_time = 0.5)
        self.clear()

    def SplitTree(self):
        n = len(example)
        sl = 0.5
        down_buff = 1.5
        layer_buff = 1

        layers = []
        finish_l = VGroup()

        # Intro

        a = ArrayGroup(example,transparent=False)
        a.arrange(RIGHT,buff=0)

        self.add(a)

        text1 = Text("Here's the idea behind merge sort:")
        text1.to_edge(UP)

        self.say(text1,extra=1)
        self.play(FadeOut(text1),run_time = 0.5)

        text2 = Text_Par("What if instead of trying to put every number in its place,\nwe just split the array in half?",scale=0.8)
        text2.to_edge(UP)

        self.say(text2,extra=-1)

        def split():
            b = VGroup(a)
            nonlocal layer_buff, finish_l, layers
            while len(b) < n:
                mobjects = VGroup()
                lines = VGroup()
                anims = []
                layers_t = []
                for i in b:
                    layers_t.append(len(i))
                    if len(i) > 1:
                        mid = (len(i)+1)//2
                        # mid = len(i)//2
                        i_l, i_r = i[:mid].copy(), i[mid:].copy()
                        l_l = always_redraw(lambda child = i_l, parent = i: Line(start = child.get_edge_center(UP),
                                        end = parent.get_edge_center(DOWN),
                                        color=GRAY,
                                        z_index = -1))
                        l_r = always_redraw(lambda  child = i_r, parent = i: Line(start = child.get_edge_center(UP),
                                        end = parent.get_edge_center(DOWN), 
                                        color=GRAY,
                                        z_index = -1))
                        lines.add(l_l,l_r)
                        mobjects.add(i_l,i_r)
                        anims.append(i_l.animate.shift(DOWN*down_buff+LEFT*layer_buff))
                        anims.append(i_r.animate.shift(DOWN*down_buff+RIGHT*layer_buff))
                        anims.append(i.animate.set_highlight(GRAY))
                    else:
                        i_c = i.copy()
                        l = always_redraw(lambda child = i_c, parent = i: Line(start = child.get_edge_center(UP),
                                        end = parent.get_edge_center(DOWN), 
                                        color=GRAY,
                                        z_index = -1))
                        mobjects.add(i_c)
                        lines.add(l)
                        anims.append(i_c.animate.shift(DOWN*down_buff))
                        anims.append(i.animate.set_highlight(GRAY))
                yield anims, mobjects, lines
                b = mobjects
                layer_buff/=2
                layers = layers_t
            finish_l = b

        g = split()

        a1, m1, l1 = next(g)
        self.add(*m1,*l1)
        self.play(LaggedStart(*a1, lag_ratio=0.2, run_time = 1.5))
        
        self.wait(1.5)

        text3 = Text("Then sort each half separately.", color=PURE_GREEN).scale(0.8)
        text3.next_to(text2,DOWN,buff=0.2)

        self.say(text3)

        self.play(LaggedStart(self.ShiftPermute(m1[0],ORIGIN,sort_perm(example[:len(example)//2]),key=mak),lag_ratio=0.25),
                  LaggedStart(self.ShiftPermute(m1[1],ORIGIN,sort_perm(example[len(example)//2:]),key=mak),lag_ratio=0.25),
                  run_time = 1.5)
        self.play(self.Gradient(m1[0],PURE_GREEN,5,1,color_STAY=True),
                  self.Gradient(m1[1],PURE_GREEN,5,1,color_STAY=True))
        self.wait(1)

        self.play(FadeOut(text2),FadeOut(text3),run_time = 0.5)
        text3_1 = Text("...but how do we sort each half?")
        text3_1.to_edge(UP).scale(0.8)

        self.play(Write(text3_1),run_time = 1)

        cat = ImageMobject("cat-pondering-cat.gif").scale(2)
        self.play(FadeIn(cat), run_time=0.5)
        self.read(text3_1,extra=0.5)
        self.play(FadeOut(cat), run_time=0.5)

        text3_2 = Text("Same trick: we split it again!", color=PURE_GREEN)
        text3_2.next_to(text3_1,DOWN,buff=0.2)


        self.play(self.Gradient(m1[0],WHITE,5,0.5,color_STAY=True),
                  self.Gradient(m1[1],WHITE,5,0.5,color_STAY=True))
        
        self.say(text3_2)

        prep_perm(m1[0],[1,3,0,2])
        t1 = self.ShiftPermute(m1[0],ORIGIN,[1,3,0,2],key=key_perm)
        prep_perm(m1[1],[0,3,1,2])
        t2 = self.ShiftPermute(m1[1],ORIGIN,[0,3,1,2],key=key_perm)
        self.play(LaggedStart(t1,lag_ratio=0.25),LaggedStart(t2,lag_ratio=0.25),run_time=0.5)

        self.wait(1.5)

        self.play(FadeOut(text3_1,text3_2),run_time = 0.5)

        self.play(
            VGroup(a,*m1).animate.scale(sl).shift(3*UP+3.5*RIGHT),
            run_time = 1.5
        )

        down_buff = 0.75
        layer_buff /= 2


        text4, text4_2 = None, None
        # ANIMATION BLOCK -----------------------------
        for level, (anims, mobjects, lines) in enumerate(g):
            self.add(*mobjects, *lines)

            split_anim = LaggedStart(
                    *anims,
                    lag_ratio=0.5,
                    run_time = len(mobjects)*0.6-0.5
                )
            if level == 0:
                text4 = Text_Par("We repeatedly split the array in half \nuntil each part contains just one element",scale = 0.5)
                text4.to_corner(UL).shift(0.3*RIGHT+DOWN)
                self.say(text4)
            if level == 1:
                text4_2 = Text_Par("Each half is treated as a smaller version \n of the same problem",scale=0.5)
                text4_2.next_to(text4,DOWN,buff=0.3)

                self.say(text4_2,extra=-0.5)
            self.play(split_anim)
            self.wait(1)



        text4_3 = Text_Par("This idea is called\nDivide and Conquer")
        text4_3.next_to(text4_2,DOWN,buff=0.3)

        self.say(text4_3,extra=1)
        

        self.play(FadeOut(*[text4, text4_2, text4_3]),run_time = 0.5)

        text5 = Text("Each part now contains just one element").scale(0.6)
        text5.next_to(text4,DOWN,buff = 0.3)

        text6 = Text_Par("A single element is already sorted,\n so all that's left is to merge\n these parts back together",scale=0.6)
        text6.next_to(text5,DOWN,buff=0.3)

        self.say(text5)
        self.say(text6,extra=-1)
        self.play(self.Gradient(finish_l,PURE_GREEN,1,3))
        self.wait(0.5)

        text7 = Text_Par("But how do we merge the parts\nwhile keeping them sorted?",scale=0.6)
        text7.next_to(text6,DOWN,buff=0.3)
        self.say(text7)

        layer_buff*=2

        self.play(FadeOut(Group(*self.mobjects)), run_time = 0.5)
        self.clear()
        return (layer_buff,finish_l,layers)

    def MergeTree(self,layer_buff,finish_l,layers):
        finish_l.shift(UP+0.1*RIGHT)
        self.play(FadeIn(finish_l),run_time = 1)
        n = len(example)
        down_buff = 0.75
        # STOP THE SPLIT

        text1 = Text_Par("With the magic of two pointers, we can start merging the arrays!",scale = 0.7)
        text1.to_edge(UP)

        self.say(text1,extra=1)

        def merge():
            nonlocal layer_buff, finish_l
            b = finish_l
            while len(b) > 1:
                mobjects = VGroup()
                lines = VGroup()
                anims = []
                temp = b.copy()
                
                # preprocess iter (if needed), ONLY ONCE
                # if len(b) % 2 == 1:
                #     i, j = 0, 0
                #     while i < n:
                #         print(i)
                #         i_c = ArrayGroup()
                #         if layers[j] == 1:
                #             i_c = ArrayGroup(*temp[i])
                #             l = always_redraw(lambda child = i_c, parent = b[i]: Line(start = child.get_edge_center(UP),
                #                         end = parent.get_edge_center(DOWN), 
                #                         color=GRAY,
                #                         z_index = -1))
                #             anims.append(i_c.animate.shift(DOWN*down_buff))
                #             anims.append(b[i].animate.set_highlight(GRAY))
                #             lines.add(l)
                #         else:
                #             i_c = ArrayGroup(*temp[i],*temp[i+1])
                #             l_l = always_redraw(lambda child = i_c, parent = b[i]: Line(start = child.get_edge_center(UP),
                #                         end = parent.get_edge_center(DOWN),
                #                         color=GRAY,
                #                         z_index = -1))
                #             l_r = always_redraw(lambda  child = i_c, parent = b[i+1]: Line(start = child.get_edge_center(UP),
                #                         end = parent.get_edge_center(DOWN), 
                #                         color=GRAY,
                #                         z_index = -1))
                #             lines.add(l_l,l_r)
                #             anims.extend(self.ShiftPermute(i_c,DOWN*down_buff+RIGHT*layer_buff,merge_perm_indices(b[i],b[i+1]),key=mak))
                #             anims.append(b[i].animate.set_highlight(GRAY))
                #             anims.append(b[i+1].animate.set_highlight(GRAY))
                #         mobjects.add(i_c)
                #         i+=layers[j]
                #         j+=1
                #     print("Preprocess finished!")
                #     print(len(mobjects))
                i = 0
                while i < len(b):
                    i_c = ArrayGroup(*temp[i],*temp[i+1])
                    l_s1 =b[i].get_edge_center(DOWN)
                    l_s2 = b[i+1].get_edge_center(DOWN)
                    move_d = DOWN*down_buff
                    move_r = RIGHT*layer_buff
                    l_f = i_c.get_edge_center(UP)+move_d
                    l_l = Line(start = l_s1, end = l_f, color=GRAY, z_index = -1)
                    l_r = Line(start = l_s2, end = l_f, color=GRAY, z_index = -1)
                    perm = merge_perm_indices(b[i], b[i+1])
                    moves = self.ShiftPermute(i_c, move_d + move_r, perm, key=mak)
                    moves = [moves[k] for k in sorted(range(len(perm)), key=perm.__getitem__)]
                    anims.append(AnimationGroup(LaggedStart(*moves, lag_ratio=0.25),
                                                b[i].animate.set_highlight(GRAY),
                                                b[i+1].animate.set_highlight(GRAY),
                                                Create(l_l),Create(l_r)))
                    i+=2
                    lines.add(l_l,l_r)
                    mobjects.add(i_c)
                
                yield anims, mobjects, lines
                b = mobjects
                layer_buff*=2
            finish_l = b

        text2 = None
        ex_lay = None
        last_lay = None
        # ANIMATION BLOCK -----------------------------
        for level, (anims, mobjects, lines) in enumerate(merge()):
            self.add(*mobjects)
            if level == 1:
                text2 = Text_Par("Each merge gives a bigger sorted array,\nso we can merge again!",scale=0.6)
                text2.to_corner(UL).shift(0.1*RIGHT+1.5*DOWN)
                self.say(text2)
                ex_lay = mobjects
            self.play(
                LaggedStart(*anims, lag_ratio=0.25),
                # *anims,
                run_time = 2
            )
            last_lay = mobjects
            self.wait(1)
        
        text3 = Text("...until only one sorted array is left").scale(0.6).next_to(text2,DOWN,buff = 0.2)
        self.say(text3)
        self.play(self.Gradient(finish_l[0],PURE_GREEN,wave_length = 7, run_time=1.5))

        self.play(FadeOut(text1,text2,text3),run_time = 1)

        text4 = Text("How fast is merge sort?").to_edge(UP)
        self.say(text4,extra=1)

        text5 = Text_Par("Say the array has N numbers.\nHow many steps does merge sort take?",scale=0.6)
        text5.to_corner(UL).shift(RIGHT*0.1+2*DOWN)
        self.say(text5,extra=0.5)

        text6 = Text_Par("Each layer moves every element exactly once.\nThat's N steps per layer.",scale=0.6)
        text6.next_to(text5,DOWN,buff = 0.2)
        text6.shift(DOWN*0.5)
        self.play(Write(text6),run_time = 1.5)
        self.play(*[i.animate(rate_func = there_and_back).set_highlight(PURE_YELLOW) for i in ex_lay],run_time = 1)
        self.read(text6,extra=1)

        self.play(FadeOut(text5,text6),run_time = 0.5)

        text7 = Text_Par("Each layer doubles the size of the arrays: \n1 → 2 → 4 → 8.\nHow many doublings to reach N?",scale=0.6)
        text7.to_corner(UL).shift(0.2*RIGHT+1.25*DOWN)
        self.say(text7,extra=1)

        text8 = Text("About log₂N, so N × log₂N steps in total.", t2c={"N × log₂N": PURE_GREEN}).scale(0.6).next_to(text7,DOWN,buff=0.2)
        text8.shift(0.5*DOWN)
        self.say(text8,extra=1)

        text9 = Text_Par("For 1000 numbers, that would be 1000 × 10 ≈ 10,000 steps.\nComparing every pair would take about 500,000. Big difference, right?", scale = 0.6)
        text9.shift(DOWN*2)
        self.say(text9,extra=3)

        others = self.mobjects
        keep = last_lay[0].copy()
        self.add(keep)
        self.play(FadeOut(*others),run_time = 1)
        self.play(keep.animate.scale(2).move_to(ORIGIN+DOWN*0.5),run_time = 0.75)
        self.wait(0.5)

        text10 = Text_Par("Split the array in half\nKeep splitting until only single numbers are left\nMerge back up with two pointers",scale=0.8)
        text10.to_edge(UP)

        self.say(text10)

        a = bar_array(example_sorted,0.5)
        a.arrange(RIGHT, buff=0.25, aligned_edge = DOWN)
        a.move_to(ORIGIN+0.75*DOWN)

        self.play(ReplacementTransform(keep,a),run_time = 1)
        self.wait(1)

        self.play(self.Gradient(a,PURE_GREEN,7,1,color_STAY=True))

        self.wait(0.5)
        self.play(FadeOut(text10))
        text11 = Text("Thanks for watching!").scale(2).to_edge(UP)
        self.say(text11,extra=1)

        text12 = Text("Made with ManimCE").scale(0.6).to_corner(DL)
        self.say(text12)

        self.wait(5)

    def intro(self):
        global big_p

        a = bar_array(example,0.5)
        a.arrange(RIGHT, buff=0.25, aligned_edge = DOWN)
        a.move_to(ORIGIN)
        
        # Intro

        # Block 1
        text1 = Text("Here are some blocks of different heights in random order").scale(0.8)
        text1.to_edge(UP)

        self.play(LaggedStart(Write(text1,run_time = 1.5),FadeIn(a,run_time = 1),lag_ratio=0.8))
        self.read(text1,extra=1)
        self.play(self.Gradient(a,PURE_RED,7,1.5))
        self.wait(1)

        # Block 2

        text1_2 = Text("(that we want to arrange from shortest to tallest)", color=GRAY).scale(0.7)
        text1_2.next_to(text1,DOWN,buff = 0.2)

        self.say(text1_2)
        self.play(a.animate(run_time = 1.5).shift(3.5*LEFT).scale(0.8))
        
        arr = Arrow(start = a.get_edge_center(RIGHT)+0.2*RIGHT,
                                        end = RIGHT,
                                        color=WHITE,
                                        z_index = -1)

        self.play(FadeIn(arr),run_time=1)

        c = a.copy()
        self.add(c)
        move_vector = 7*RIGHT

        self.play(LaggedStart(self.ShiftPermute(c,move_vector,sort_perm(example),0.2,key = get_height),lag_ratio=0.2),
                  run_time = 2)
        
        self.wait(0.5)
        self.play(self.Gradient(c,PURE_GREEN,7,1.5,color_STAY=True))
        self.wait(1)
        self.play(FadeOut(text1),FadeOut(text1_2),run_time = 1)

        self.play(FadeOut(arr),FadeOut(c),a.animate.shift(RIGHT*3.5).scale(1.25),run_time = 1.5)

        # Block 3

        perm1 = [1, 0, 3, 2, 4, 5, 7, 6]
        perm2 = [0, 2, 1, 3, 4, 6, 5, 7]

        text2 = Text("But how do we do it?")
        text2.to_edge(UP)

        self.say(text2,extra=0.75)

        prep_perm(a,perm1)

        self.play(LaggedStart(
            self.ShiftPermute(a,ORIGIN,perm1,0.25,key=key_perm), lag_ratio=0.2, run_time = 1.5))
        
        self.wait(0.5)
        self.play(self.Gradient(a,PURE_RED,7,1.5))
        self.wait(1)
        self.play(FadeOut(text2),run_time = 0.5)

        text3 = Text("There are many algorithms to do so!")
        text3.to_edge(UP)

        self.say(text3)

        prep_perm(a,perm2)
        self.play(LaggedStart(
            self.ShiftPermute(a,ORIGIN,perm2,0.25,key=key_perm), lag_ratio=0.2, run_time = 1.5))
        
        self.wait(0.5)
        self.play(self.Gradient(a,PURE_RED,7,1.5))
        self.wait(1)
        self.play(FadeOut(text3),run_time = 0.5)

        text4 = Text("One of these algorithms is merge sort").scale(0.8)
        text4.to_edge(UP)

        self.say(text4)

        self.play(LaggedStart(
            self.ShiftPermute(a,ORIGIN,[get_height(i)*2 - 1 for i in a],0.25,key=get_height), lag_ratio=0.2, run_time = 1.5))
        self.wait(0.5)
        self.play(self.Gradient(a,PURE_GREEN,7,1.5,color_STAY = True))
        self.wait(1)
        self.play(a.animate.set_color(WHITE),run_time = 1)
        self.wait(0.5)
        prep_perm(a,example_perm)

        self.play(FadeOut(text4),run_time = 0.5)
        
        b = ArrayGroup(example_sorted,transparent=False)
        b.arrange(RIGHT,buff=0)

        text5 = Text_Par("Let's switch to numbers for readability\n(each number is the height of its block) and shuffle them").scale(0.7)
        text5.to_edge(UP)

        self.say(text5)
        
        self.play(ReplacementTransform(a,b), run_time = 1.5)
        self.wait(0.5)

        # prep_perm(b,example_perm)

        self.play(LaggedStart(self.ShiftPermute(b,ORIGIN,example_perm,0), lag_ratio=0.2, run_time = 1.5))
        self.wait(1.5)
        self.play(FadeOut(text5),run_time = 0.5)
        self.clear()

    def construct(self):
        self.intro() # finished. 59s
        layer_buff, finish_l, layers = self.SplitTree() # finished. 1m 9s
        self.TwoPointers() # finished, 1m 14s
        self.MergeTree(layer_buff,finish_l,layers) # finished 1m 21s