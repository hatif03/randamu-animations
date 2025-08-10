from manim import *

# Define a color scheme for clarity
BIDDER_COLOR = BLUE
AUCTION_HOUSE_COLOR = TEAL
BOX_COLOR = GRAY
KEY_COLOR = GOLD
WINNER_COLOR = GREEN
DRAND_COLOR = PURPLE

class SealedBidAuction(Scene):
    def construct(self):
        # --- SCENE SETUP ---
        title = Title("Sealed-Bid Auction with Timelock Encryption", font_size=48)
        self.play(Write(title))
        self.wait(0.5)

        # 1. Create Auction House
        auction_house = RoundedRectangle(
            width=3, height=2.5, 
            corner_radius=0.3,
            color=AUCTION_HOUSE_COLOR, 
            fill_opacity=0.3,
            stroke_width=3
        )
        auction_label = Text("Auction House", font_size=32, color=AUCTION_HOUSE_COLOR)
        auction_label.next_to(auction_house, DOWN, buff=0.3)
        auction_group = VGroup(auction_house, auction_label)
        
        self.play(
            FadeIn(auction_house, scale=0.8),
            Write(auction_label)
        )
        self.wait(0.5)

        # 2. Create Bidders in a circle around the auction house
        num_bidders = 4
        bidders = VGroup()
        bidder_positions = []
        
        for i in range(num_bidders):
            angle = i * (2 * PI / num_bidders) - PI/2  # Start from top
            radius = 4
            pos = np.array([radius * np.cos(angle), radius * np.sin(angle), 0])
            bidder_positions.append(pos)
            
            # Create bidder representation
            bidder_circle = Circle(radius=0.4, color=BIDDER_COLOR, fill_opacity=0.6)
            bidder_label = Text(f"Bidder {i+1}", font_size=20, color=BIDDER_COLOR)
            bidder_label.next_to(bidder_circle, DOWN, buff=0.2)
            
            bidder = VGroup(bidder_circle, bidder_label).move_to(pos)
            bidders.add(bidder)

        # Animate bidders appearing
        self.play(LaggedStartMap(
            FadeIn, bidders, 
            lag_ratio=0.3,
            run_time=1.5
        ))
        self.wait(0.5)

        # 3. Show bid submission process
        submission_text = Text("Bidders submit encrypted bids", font_size=32).to_corner(UL)
        self.play(Transform(title, submission_text))
        self.wait(0.5)

        # Create encrypted bid boxes
        encrypted_boxes = VGroup()
        bid_amounts = [105, 120, 95, 125]  # Bid amounts for each bidder
        
        for i, bidder in enumerate(bidders):
            # Create encrypted box
            box = RoundedRectangle(
                width=0.8, height=0.8,
                corner_radius=0.1,
                color=BOX_COLOR,
                fill_opacity=0.8,
                stroke_width=2
            )
            
            # Add lock symbol
            lock = Text("🔒", font_size=24).move_to(box.get_center())
            encrypted_box = VGroup(box, lock)
            
            # Position box near bidder
            encrypted_box.move_to(bidder.get_center())
            encrypted_boxes.add(encrypted_box)

        # Show boxes appearing
        self.play(LaggedStartMap(
            FadeIn, encrypted_boxes,
            lag_ratio=0.2,
            run_time=1
        ))
        self.wait(0.5)

        # 4. Animate boxes moving to auction house
        self.play(LaggedStartMap(
            ApplyMethod, encrypted_boxes,
            lambda m: (m.move_to, auction_house.get_center() + np.random.uniform(-0.8, 0.8, 3)),
            lag_ratio=0.1,
            run_time=2
        ))
        self.wait(0.5)

        # 5. Show countdown timer
        timer_text = Text("Auction closes. Waiting for timelock release...", font_size=28).to_corner(UL)
        self.play(Transform(title, timer_text))
        self.wait(0.5)

        # Create timer display
        timer_label = Text("Time until reveal:", font_size=24, color=YELLOW)
        timer_value = Integer(5, font_size=36, color=YELLOW)
        timer_group = VGroup(timer_label, timer_value).arrange(RIGHT, buff=0.3)
        timer_group.to_edge(UP, buff=1.5)
        
        self.play(Write(timer_group))
        self.wait(0.5)

        # 6. Animate countdown
        for i in range(5, 0, -1):
            self.play(
                timer_value.animate.set_value(i-1),
                run_time=0.6
            )
        
        # Show "Time's up!"
        time_up_text = Text("Time's up!", font_size=36, color=RED)
        time_up_text.move_to(timer_group)
        self.play(
            Transform(timer_group, time_up_text),
            run_time=0.5
        )
        self.wait(0.5)

        # 7. Introduce drand network
        drand_text = Text("drand network", font_size=32, color=DRAND_COLOR)
        drand_text.to_edge(LEFT, buff=1.5)
        
        reveal_text = Text("Drand reveals the key! Bids are unlocked.", font_size=28).to_corner(UL)
        self.play(Transform(title, reveal_text))
        
        self.play(Write(drand_text))
        self.wait(0.5)

        # 8. Create and animate the key
        key = Text("🔑", font_size=48, color=KEY_COLOR)
        key.next_to(drand_text, RIGHT, buff=0.5)
        
        self.play(FadeIn(key, scale=0.5))
        self.wait(0.5)

        # 9. Key travels to auction house
        self.play(
            key.animate.move_to(auction_house.get_center()).scale(1.5),
            run_time=1.5
        )

        # 10. Key unlocks all boxes simultaneously
        unlock_effect = VGroup()
        for box in encrypted_boxes:
            # Create unlock flash effect
            flash = Circle(radius=1, color=KEY_COLOR, fill_opacity=0.3)
            flash.move_to(box.get_center())
            unlock_effect.add(flash)

        self.play(
            # Fade out locks
            *[FadeOut(box[1]) for box in encrypted_boxes],
            # Show unlock effect
            *[FadeIn(flash) for flash in unlock_effect],
            # Key disappears
            key.animate.scale(2).fade(1),
            run_time=1.5
        )

        # Remove unlock effects
        self.play(*[FadeOut(flash) for flash in unlock_effect])

        # 11. Reveal bid amounts
        bid_reveals = VGroup()
        for i, box in enumerate(encrypted_boxes):
            bid_text = Text(f"${bid_amounts[i]}", font_size=24, color=WHITE)
            bid_text.move_to(box[0].get_center())
            bid_reveals.add(bid_text)

        self.play(LaggedStartMap(
            Write, bid_reveals,
            lag_ratio=0.2,
            run_time=1
        ))
        self.wait(1)

        # 12. Highlight winner
        winner_index = np.argmax(bid_amounts)
        winner_box = encrypted_boxes[winner_index][0]  # Just the box, not the lock
        winner_bid = bid_reveals[winner_index]
        
        winner_highlight = SurroundingRectangle(
            VGroup(winner_box, winner_bid), 
            color=WINNER_COLOR,
            stroke_width=4,
            corner_radius=0.1
        )
        winner_text = Text("WINNER!", font_size=28, color=WINNER_COLOR, weight=BOLD)
        winner_text.next_to(winner_highlight, UP, buff=0.3)

        self.play(
            Create(winner_highlight),
            Write(winner_text)
        )
        self.wait(2)

        # 13. Final fade out
        self.play(
            *[FadeOut(mob) for mob in self.mobjects],
            run_time=1.5
        )