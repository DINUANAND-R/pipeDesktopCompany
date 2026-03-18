"""
Animation utilities for smooth UI transitions and effects
"""
import customtkinter as ctk
from typing import Callable, Optional


class AnimationHelper:
    """Helper class for creating smooth animations in CustomTkinter"""
    
    @staticmethod
    def fade_in(widget, duration=300, delay=0, callback: Optional[Callable] = None):
        """
        Fade in a widget by animating its opacity
        
        Args:
            widget: The widget to animate
            duration: Animation duration in milliseconds
            delay: Delay before starting animation in milliseconds
            callback: Optional callback function to call after animation completes
        """
        steps = 20
        step_duration = duration // steps
        
        def animate(step=0):
            if step <= steps:
                # Calculate alpha value (0.0 to 1.0)
                alpha = step / steps
                
                # For CTkFrame and similar widgets, we can't directly set opacity
                # but we can simulate it by adjusting the widget's appearance
                try:
                    # This is a workaround - we'll use grid/pack with different delays
                    if step == 0:
                        widget.configure(fg_color=("transparent", "transparent"))
                    elif step == steps:
                        # Restore original color
                        widget.configure(fg_color=widget.cget("fg_color"))
                except:
                    pass
                
                widget.after(step_duration, lambda: animate(step + 1))
            elif callback:
                callback()
        
        if delay > 0:
            widget.after(delay, animate)
        else:
            animate()
    
    @staticmethod
    def slide_in(widget, direction="left", duration=300, delay=0, callback: Optional[Callable] = None):
        """
        Slide in a widget from a direction
        
        Args:
            widget: The widget to animate
            direction: Direction to slide from ("left", "right", "top", "bottom")
            duration: Animation duration in milliseconds
            delay: Delay before starting animation
            callback: Optional callback function
        """
        # Store original position
        original_x = widget.winfo_x()
        original_y = widget.winfo_y()
        
        # Calculate start position based on direction
        if direction == "left":
            start_x = -widget.winfo_width()
            start_y = original_y
        elif direction == "right":
            start_x = widget.winfo_width()
            start_y = original_y
        elif direction == "top":
            start_x = original_x
            start_y = -widget.winfo_height()
        else:  # bottom
            start_x = original_x
            start_y = widget.winfo_height()
        
        steps = 20
        step_duration = duration // steps
        
        def animate(step=0):
            if step <= steps:
                progress = step / steps
                # Ease out cubic
                progress = 1 - pow(1 - progress, 3)
                
                current_x = start_x + (original_x - start_x) * progress
                current_y = start_y + (original_y - start_y) * progress
                
                try:
                    widget.place(x=current_x, y=current_y)
                except:
                    pass
                
                widget.after(step_duration, lambda: animate(step + 1))
            elif callback:
                callback()
        
        if delay > 0:
            widget.after(delay, animate)
        else:
            animate()
    
    @staticmethod
    def scale_in(widget, duration=200, delay=0, callback: Optional[Callable] = None):
        """
        Scale in a widget from 0 to full size
        
        Args:
            widget: The widget to animate
            duration: Animation duration in milliseconds
            delay: Delay before starting animation
            callback: Optional callback function
        """
        # Note: CTk doesn't support direct scaling, so we'll simulate with configure
        steps = 15
        step_duration = duration // steps
        
        def animate(step=0):
            if step <= steps:
                scale = step / steps
                # Ease out back
                scale = 1 + (scale - 1) * (1.70158 + 1) - 1.70158 * pow(scale - 1, 3)
                
                # We can't actually scale, but we can create the illusion
                # by temporarily hiding and showing
                if step == 0:
                    widget.configure(height=1, width=1)
                elif step == steps:
                    widget.configure(height=widget.winfo_reqheight(), 
                                   width=widget.winfo_reqwidth())
                
                widget.after(step_duration, lambda: animate(step + 1))
            elif callback:
                callback()
        
        if delay > 0:
            widget.after(delay, animate)
        else:
            animate()
    
    @staticmethod
    def pulse(widget, duration=1000, repeat=True):
        """
        Create a pulsing effect on a widget
        
        Args:
            widget: The widget to animate
            duration: Duration of one pulse cycle in milliseconds
            repeat: Whether to repeat the animation
        """
        steps = 30
        step_duration = duration // steps
        
        def animate(step=0):
            if step <= steps:
                # Create a sine wave effect
                import math
                scale = 1 + 0.05 * math.sin(step / steps * 2 * math.pi)
                
                # Simulate pulse with opacity or color changes
                try:
                    # Get current colors
                    fg_color = widget.cget("fg_color")
                    if isinstance(fg_color, tuple):
                        # Alternate between slightly lighter and darker
                        pass
                except:
                    pass
                
                widget.after(step_duration, lambda: animate(step + 1))
            elif repeat:
                animate(0)
        
        animate()
    
    @staticmethod
    def add_hover_effect(widget, scale=1.05, duration=150, color_shift=True):
        """
        Add hover effect to a widget
        
        Args:
            widget: The widget to add hover effect to
            scale: Scale factor on hover (simulated)
            duration: Transition duration in milliseconds
            color_shift: Whether to shift color on hover
        """
        original_cursor = widget.cget("cursor") if hasattr(widget, "cget") else ""
        
        def on_enter(event):
            widget.configure(cursor="hand2")
            # Simulate scale by adjusting padding or size
            try:
                current_height = widget.cget("height")
                current_width = widget.cget("width")
                if current_height and current_width:
                    widget.configure(
                        height=int(current_height * scale),
                        width=int(current_width * scale)
                    )
            except:
                pass
        
        def on_leave(event):
            widget.configure(cursor=original_cursor)
            # Restore original size
            try:
                current_height = widget.cget("height")
                current_width = widget.cget("width")
                if current_height and current_width:
                    widget.configure(
                        height=int(current_height / scale),
                        width=int(current_width / scale)
                    )
            except:
                pass
        
        widget.bind("<Enter>", on_enter)
        widget.bind("<Leave>", on_leave)
    
    @staticmethod
    def stagger_children(parent, delay_between=50, animation_type="fade"):
        """
        Animate children widgets with staggered delays
        
        Args:
            parent: Parent widget containing children to animate
            delay_between: Delay between each child animation in milliseconds
            animation_type: Type of animation ("fade", "slide", "scale")
        """
        children = parent.winfo_children()
        
        for i, child in enumerate(children):
            delay = i * delay_between
            
            if animation_type == "fade":
                AnimationHelper.fade_in(child, delay=delay)
            elif animation_type == "slide":
                AnimationHelper.slide_in(child, direction="left", delay=delay)
            elif animation_type == "scale":
                AnimationHelper.scale_in(child, delay=delay)
    
    @staticmethod
    def flash_widget(widget, color=("green", "lightgreen"), duration=500):
        """
        Flash a widget with a color
        
        Args:
            widget: The widget to flash
            color: Color to flash (can be tuple for light/dark mode)
            duration: Duration of the flash in milliseconds
        """
        try:
            original_fg = widget.cget("fg_color")
            original_text_color = widget.cget("text_color") if hasattr(widget, "cget") else None
            
            # Flash to new color
            widget.configure(fg_color=color)
            
            # Restore original color after duration
            def restore():
                widget.configure(fg_color=original_fg)
                if original_text_color:
                    widget.configure(text_color=original_text_color)
            
            widget.after(duration, restore)
        except:
            pass
    
    @staticmethod
    def smooth_scroll_to(scrollable_frame, target_y, duration=300):
        """
        Smoothly scroll to a position in a scrollable frame
        
        Args:
            scrollable_frame: The CTkScrollableFrame to scroll
            target_y: Target Y position (0.0 to 1.0)
            duration: Duration of scroll animation in milliseconds
        """
        steps = 20
        step_duration = duration // steps
        
        try:
            # Get current scroll position
            current_y = scrollable_frame._parent_canvas.yview()[0]
        except:
            return
        
        def animate(step=0):
            if step <= steps:
                progress = step / steps
                # Ease in-out
                progress = progress * progress * (3 - 2 * progress)
                
                new_y = current_y + (target_y - current_y) * progress
                
                try:
                    scrollable_frame._parent_canvas.yview_moveto(new_y)
                except:
                    pass
                
                scrollable_frame.after(step_duration, lambda: animate(step + 1))
        
        animate()
    
    @staticmethod
    def loading_spinner(parent, size=50, duration=1000):
        """
        Create a loading spinner animation
        
        Args:
            parent: Parent widget to place spinner in
            size: Size of the spinner
            duration: Duration of one rotation in milliseconds
            
        Returns:
            The spinner widget (CTkLabel with rotating text)
        """
        spinner = ctk.CTkLabel(
            parent,
            text="⟳",
            font=ctk.CTkFont(size=size),
            text_color=("gray30", "gray70")
        )
        
        # Rotation animation
        rotation_chars = ["⠋", "⠙", "⠹", "⠸", "⠼", "⠴", "⠦", "⠧", "⠇", "⠏"]
        
        def animate(index=0):
            if spinner.winfo_exists():
                spinner.configure(text=rotation_chars[index % len(rotation_chars)])
                spinner.after(duration // len(rotation_chars), 
                            lambda: animate(index + 1))
        
        animate()
        return spinner
    
    @staticmethod
    def ripple_effect(widget, event, duration=600):
        """
        Create a ripple effect on widget click
        
        Args:
            widget: The widget to create ripple on
            event: The click event
            duration: Duration of the ripple animation
        """
        # Create a temporary overlay for ripple
        try:
            # Flash the widget briefly
            AnimationHelper.flash_widget(widget, color=("gray80", "gray40"), duration=duration)
        except:
            pass
