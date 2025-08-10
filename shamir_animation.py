from manim import *
import random

# A modern, clean color scheme
config.background_color = "#1E222A"
TEXT_COLOR = WHITE
PRIMARY_COLOR = TEAL
SECONDARY_COLOR = BLUE
HIGHLIGHT_COLOR = YELLOW
SECRET_COLOR = GOLD
POINT_COLOR = RED

class ShamirFinal(Scene):
    def construct(self):
        # --- CONFIGURATION (Matches your write-up) ---
        SECRET = 4      # s (the secret value)
        THRESHOLD = 4   # t (shares needed for reconstruction)
        NUM_SHARES = 6  # n (total shares generated)

        # --- SCENE SETUP ---
        # Define screen positions for text to prevent overlap
        title_pos = UP * 3.5
        text_pos_ur = UP * 3 + RIGHT * 3
        text_pos_ul = UP * 3 + LEFT * 3.5

        main_title = Text("Shamir's Secret Sharing Explained", color=TEXT_COLOR, font_size=40).move_to(title_pos)
        self.play(Write(main_title))
        self.wait(2)

        # --- GRAPH SETUP ---
        axes = Axes(
            x_range=[-1, NUM_SHARES + 1, 1],
            y_range=[-10, 50, 10],
            axis_config={"color": SECONDARY_COLOR},
            x_axis_config={"numbers_to_include": np.arange(1, NUM_SHARES + 1)},
        ).add_coordinates()
        
        # Animate the transition from title screen to graph view
        self.play(
            main_title.animate.to_corner(UL, buff=0.7).scale(0.6),
            Create(axes, run_time=2)
        )
        self.wait(1)

        # 1. Define the secret 's' on the y-axis
        secret_point = Dot(axes.c2p(0, SECRET), color=SECRET_COLOR, radius=0.15)
        secret_label = MathTex(r"s = f(0)", color=SECRET_COLOR).next_to(secret_point, LEFT, buff=0.3)

        self.play(FadeIn(secret_point, scale=1.5), Write(secret_label))
        self.wait(1)

        # 2. Create the random polynomial of degree t-1 (cubic)
        poly_coeffs = [2, -5, 1, SECRET] # [a3, a2, a1, s]
        graph = axes.plot(
            lambda x: np.polyval(poly_coeffs, x),
            x_range=[-0.5, NUM_SHARES, 0.01],
            color=PRIMARY_COLOR
        )
        poly_eq = MathTex(r"f(x) = s + a_1x + \dots + a_{t-1}x^{t-1}", color=PRIMARY_COLOR).to_corner(UR)
        
        self.play(Write(poly_eq))
        self.play(Create(graph), run_time=2)
        self.wait(2)

        # 3. Generate and distribute share points (i, f(i))
        share_points_coords = [(i, np.polyval(poly_coeffs, i)) for i in range(1, NUM_SHARES + 1)]
        share_dots = VGroup(*[Dot(axes.c2p(x, y), color=POINT_COLOR) for x, y in share_points_coords])
        share_labels = VGroup(*[MathTex(f"P_{x}", color=POINT_COLOR).next_to(dot, UP, buff=0.2) for x, dot in zip(range(1, NUM_SHARES + 1), share_dots)])

        self.play(LaggedStart(*[FadeIn(dot, scale=1.2) for dot in share_dots], lag_ratio=0.5))
        self.play(Write(share_labels))
        self.wait(2)

        # --- PART 2: RECONSTRUCTION ---

        # Animate a clean transition to the next part
        self.play(FadeOut(graph), FadeOut(poly_eq))
        self.wait(1)

        # 1. Show that fewer than the threshold points are not enough
        insufficient_text = Text(f"With < {THRESHOLD} points, the secret is safe.", font_size=32).to_corner(UR)
        self.play(Write(insufficient_text))

        # Hide some shares, leaving fewer than the threshold
        visible_dots = VGroup(share_dots[0], share_dots[2], share_dots[4])
        hidden_dots = VGroup(share_dots[1], share_dots[3], share_dots[5])
        hidden_labels = VGroup(share_labels[1], share_labels[3], share_labels[5])
        self.play(FadeOut(hidden_dots), FadeOut(hidden_labels))
        self.wait(1)

        # Animate multiple different "imposter" curves
        imposter_curves = VGroup()
        for color in [ORANGE, PURPLE, GREEN]:
            temp_graph = self.get_random_cubic_through_points(axes, visible_dots)
            temp_graph.set_color(color).set_stroke(width=3, opacity=0.8)
            imposter_curves.add(temp_graph)
        
        self.play(LaggedStart(*[Create(curve) for curve in imposter_curves], lag_ratio=0.7, run_time=3))
        self.wait(1)
    # ...existing code...

        # Re-draw the original unique polynomial
        reconstructed_graph = graph.copy()
        self.play(Create(reconstructed_graph, run_time=2))
        self.wait(1)

        # Highlight the final secret reveal
        self.play(Indicate(secret_point, color=HIGHLIGHT_COLOR, scale=3, run_time=2))
        revealed_text = MathTex(r"s", color=HIGHLIGHT_COLOR, font_size=48).move_to(secret_label.get_center())
        self.play(Transform(secret_label, revealed_text))
        self.wait(4)

        # Final clean fade out
    # ...existing code...

    def get_random_cubic_through_points(self, axes, dots):
        """Helper function to create a random-looking cubic curve through given points."""
        points = [axes.p2c(dot.get_center()) for dot in dots]
        x_coords = [p[0] for p in points]
        
        # Add a random fourth point to define a unique cubic for visualization
        new_point_x = random.uniform(1.5, 4.5)
        while any(abs(new_point_x - x) < 0.5 for x in x_coords):
             new_point_x = random.uniform(1.5, 4.5)
        new_point_y = random.uniform(-5, 45)
        
        all_points = points + [(new_point_x, new_point_y)]
        x_coords, y_coords = zip(*all_points)

        coeffs = np.polyfit(x_coords, y_coords, 3) # Fit a cubic polynomial
        return axes.plot(lambda x: np.polyval(coeffs, x), x_range=[-0.5, 6])