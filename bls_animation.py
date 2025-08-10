from manim import *

# Define a consistent color scheme
config.background_color = "#1E222A"
CURVE_COLOR = BLUE
POINT_G_COLOR = WHITE
POINT_P_COLOR = PURPLE
POINT_H_COLOR = TEAL
SIGNATURE_COLOR = GOLD
RESULT_COLOR = YELLOW

class BLSSignature(Scene):
    def construct(self):
        # --- SCENE SETUP ---
        title = Title("The BLS Signature \& Verification Process")
        self.play(Write(title))

        # Define axes for coordinate mapping
        axes = Axes(
            x_range=[-2, 3],
            y_range=[-3, 3],
            axis_config={"color": WHITE},
        ).scale(2).shift(DOWN*0.5)

        # Define an elliptic curve for visualization
        # y^2 = x^3 - 3x + 3
        def curve_func(x):
            val = x**3 - 3*x + 3
            return val**0.5 if val >= 0 else None

        curve = axes.plot(
            curve_func,
            x_range=[-1.67, 2.2],
            color=CURVE_COLOR,
        )
        curve_bottom = axes.plot(
            lambda x: -curve_func(x) if curve_func(x) is not None else None,
            x_range=[-1.67, 2.2],
            color=CURVE_COLOR,
        )
        curve_group = VGroup(axes, curve, curve_bottom)
        self.play(Create(curve_group))
        self.wait(1)

        # --- PART 1: SIGNING ---
        part1_title = Text("Part 1: Signing the Message", font_size=36).to_corner(UL)
        self.play(Transform(title, part1_title))

        # 1. Define points on the curve by providing their coordinates using axes.c2p
        h_point = Dot(axes.c2p(-1, curve_func(-1)), color=POINT_H_COLOR)
        h_label = MathTex("H(m)", color=POINT_H_COLOR).next_to(h_point, UL)
        self.play(FadeIn(h_point), Write(h_label))
        self.wait(1)

        # 2. Introduce the private key
        pk_text = MathTex("pk", color=SIGNATURE_COLOR, font_size=60).to_corner(UR)
        self.play(Write(pk_text))

        # 3. "Multiply" H(m) by pk to create the signature S
        signature_point = Dot(axes.c2p(2, -curve_func(2)), color=SIGNATURE_COLOR)
        signature_label = MathTex("S = pk \cdot H(m)", color=SIGNATURE_COLOR).next_to(signature_point, DR)

        arrow = Arrow(h_point.get_center(), signature_point.get_center(), buff=0.1, color=WHITE)
        multiply_text = MathTex(r"\times pk").next_to(arrow.get_center(), UP)

        self.play(GrowArrow(arrow), Write(multiply_text))
        self.play(FadeIn(signature_point, scale=1.5), Write(signature_label))
        self.wait(2)

        # --- Cleanup for Part 2 ---
        self.play(FadeOut(arrow), FadeOut(multiply_text), FadeOut(pk_text))
        self.wait(1)

        # --- PART 2: VERIFICATION ---
        part2_title = Text("Part 2: Verification", font_size=36).to_corner(UL)
        self.play(Transform(title, part2_title))

        # 1. Introduce G (generator) and P (public key)
        g_point = Dot(axes.c2p(-1.5, curve_func(-1.5)), color=POINT_G_COLOR)
        g_label = MathTex("G", color=POINT_G_COLOR).next_to(g_point, UL)
        p_point = Dot(axes.c2p(1.5, -curve_func(1.5)), color=POINT_P_COLOR)
        p_label = MathTex("P", color=POINT_P_COLOR).next_to(p_point, UR)
        self.play(FadeIn(g_point), Write(g_label), FadeIn(p_point), Write(p_label))
        self.wait(1)

        # 2. Display the verification equation
        equation = MathTex(r"e(P, H(m))", r"=", r"e(G, S)", font_size=48).to_edge(UP, buff=1.5)
        equation[0].set_color_by_tex_to_color_map({"P": POINT_P_COLOR, "H(m)": POINT_H_COLOR})
        equation[2].set_color_by_tex_to_color_map({"G": POINT_G_COLOR, "S": SIGNATURE_COLOR})
        self.play(Write(equation))
        self.wait(2)

        # 3. Animate the two pairings happening separately
        # Left side pairing: e(P, H(m))
        pairing_box1 = SurroundingRectangle(equation[0], buff=0.2)
        result1 = VGroup(
            Square(color=RESULT_COLOR, fill_opacity=0.3, side_length=1),
            MathTex("v_1", color=RESULT_COLOR)
        ).shift(LEFT*3 + DOWN*1.5)

        self.play(Create(pairing_box1))
        self.play(
            Transform(VGroup(p_point.copy(), h_point.copy()), result1[0]),
            run_time=1.5
        )
        self.play(Write(result1[1]))
        self.wait(1)

        # Right side pairing: e(G, S)
        pairing_box2 = SurroundingRectangle(equation[2], buff=0.2)
        result2 = VGroup(
            Square(color=RESULT_COLOR, fill_opacity=0.3, side_length=1),
            MathTex("v_2", color=RESULT_COLOR)
        ).shift(RIGHT*3 + DOWN*1.5)

        self.play(Create(pairing_box2))
        self.play(
            Transform(VGroup(g_point.copy(), signature_point.copy()), result2[0]),
            run_time=1.5
        )
        self.play(Write(result2[1]))
        self.wait(1)

        # 4. Show the results are identical
        check_mark = Text("✔", color=GREEN, font_size=96).next_to(equation[1])
        self.play(
            result1.animate.move_to(LEFT*0.75 + DOWN*1.5),
            result2.animate.move_to(RIGHT*0.75 + DOWN*1.5),
        )
        self.play(Write(check_mark))
        self.wait(3)

        # Final fade out
        self.play(FadeOut(*self.mobjects))