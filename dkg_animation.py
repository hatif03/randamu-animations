from manim import *
import numpy as np
import itertools

# Use a clean, modern color scheme
config.background_color = "#1E222A"
NODE_COLOR = BLUE
SECRET_COLORS = [TEAL, GREEN, PURPLE, ORANGE]
MASTER_KEY_COLOR = GOLD

class DKGinAction(Scene):
    def construct(self):
        # --- CONFIGURATION ---
        num_nodes = 4
        # Create a simple polynomial for each node: f(x) = ax + s
        # Each node has its own secret 's' and random 'a'
        node_secrets = [(1, 2), (0.5, 4), (-1, 1), (-0.5, 3)] # (a, s) pairs

        # --- SCENE SETUP ---
        title = Title("Distributed Key Generation (DKG) in Action")
        self.play(Write(title))

        # Create nodes in a circle
        nodes = VGroup(*[
            VGroup(
                Circle(radius=0.5, color=NODE_COLOR, fill_opacity=0.5),
                Text(f"N{i+1}", font_size=24)
            ).move_to(
                np.array([np.cos(i * 2 * PI / num_nodes), np.sin(i * 2 * PI / num_nodes), 0]) * 3
            )
            for i in range(num_nodes)
        ])
        self.play(FadeIn(nodes, lag_ratio=0.5))
        self.wait(1)

        # --- PHASE 1: EACH NODE GENERATES ITS OWN SECRET POLYNOMIAL ---
        phase1_text = Text("1. Each node creates a secret polynomial", font_size=32).to_corner(UL)
        self.play(Transform(title, phase1_text))

        # Briefly visualize each node's secret curve
        all_graphs = VGroup()
        for i in range(num_nodes):
            a, s = node_secrets[i]
            graph = FunctionGraph(
                lambda x: a * x + s,
                x_range=[-1, 5],
                color=SECRET_COLORS[i]
            ).scale(0.3).move_to(nodes[i])
            all_graphs.add(graph)

        self.play(LaggedStart(*[Create(g) for g in all_graphs], lag_ratio=0.5))
        self.play(LaggedStart(*[FadeOut(g) for g in all_graphs], lag_ratio=0.5))
        self.wait(1)

        # --- PHASE 2: NODES EXCHANGE SHARES ---
        phase2_text = Text("2. Nodes securely exchange shares with each other", font_size=32).to_corner(UL)
        self.play(Transform(title, phase2_text))

        # Calculate shares: each node i gives share (j, f_i(j)) to node j
        all_shares = VGroup()
        for i, j in itertools.permutations(range(num_nodes), 2):
            start_node = nodes[i]
            end_node = nodes[j]
            share_dot = Dot(start_node.get_center(), color=SECRET_COLORS[i], radius=0.08)
            
            # *** THE FIX IS HERE ***
            # We attach the target node's index to the dot itself.
            share_dot.target_node_index = j
            
            all_shares.add(share_dot)
            self.play(share_dot.animate.move_to(end_node.get_center()), run_time=0.5)

        # Group shares at each node by scattering them around the center
        self.play(*[
            s.animate.move_to(
                nodes[s.target_node_index].get_center() + np.random.uniform(-0.2, 0.2, 3)
            )
            for s in all_shares
        ], run_time=1)
        self.wait(2)


        # --- PHASE 3: COMBINING SHARES TO FORM THE MASTER KEY ---
        phase3_text = Text("3. Each node combines shares to form a master secret share", font_size=32).to_corner(UL)
        self.play(Transform(title, phase3_text))
        self.play(FadeOut(all_shares)) # Fade out individual shares for clarity

        # Define the master polynomial: P(x) = sum of all f_i(x)
        master_a = sum(s[0] for s in node_secrets)
        master_s = sum(s[1] for s in node_secrets)

        master_graph = axes = Axes(
                x_range=[-1, 5],
                y_range=[-2, 12],
                axis_config={"color": GREY}
            ).add(FunctionGraph(
                lambda x: master_a * x + master_s,
                x_range=[-1, 5],
                color=MASTER_KEY_COLOR
            )).scale(0.8).to_edge(DOWN, buff=1)


        # Each node i calculates its master share: P(i) = sum of f_j(i) for all j
        master_share_points = VGroup()
        for i in range(num_nodes):
            x_coord = i + 1
            y_coord = master_a * x_coord + master_s
            master_share_points.add(Dot(master_graph.c2p(x_coord, y_coord), color=MASTER_KEY_COLOR, radius=0.1))

        # Visualize the creation of the master curve and the shares on it
        self.play(Create(master_graph))
        self.play(LaggedStart(*[FadeIn(p, scale=1.5) for p in master_share_points]))
        self.wait(2)

        # Final concluding text
        final_text = Text("A shared secret key is created without a trusted dealer.\nNo single node ever knew the master secret.",
                          font_size=34, line_spacing=1.5).move_to(nodes.get_center() + UP * 0.5)
        self.play(FadeOut(nodes), Write(final_text))
        self.wait(4)

        # Fade out everything
        self.play(FadeOut(*self.mobjects))