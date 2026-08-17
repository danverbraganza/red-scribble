/**
 * A hover tooltip that lives on ``document.body`` rather than next to its
 * target, positioned (fixed) just below the target on mouseenter.
 *
 * Content in scroll/overflow containers (dockview tabs, the virtualized message
 * list) can use neither of the app's usual tooltip mechanisms. Native ``title``
 * is suppressed on dockview's draggable tabs (Chromium hides ``title`` tooltips
 * on draggable elements and their descendants), and a CSS ``::after`` bubble is
 * clipped by the overflow container. A body-level, fixed-position element driven
 * by our own mouseenter/mouseleave avoids both: it is not a native tooltip, and
 * it is not inside the clipping container.
 *
 * Two content modes: ``setText`` for a plain string (the tab liveness dot), and
 * ``setContent`` for a rich DOM node (a Red Scribble scribble's detail card).
 * ``align`` picks between centring the bubble under the target (the dot) and
 * left-anchoring a wider card to the target's left edge, clamped to the viewport.
 */
export interface HoverTooltipOptions {
  /** CSS class on the bubble element. Defaults to ``dv-tab-hover-tooltip``. */
  className?: string;
  /** ``center`` (default) pins the bubble's centre under the target; ``left``
   *  pins its left edge to the target's left edge, clamped to the viewport. */
  align?: "center" | "left";
}

export interface HoverTooltip {
  /** Set the plain text shown on hover, or ``null`` to disable the tooltip. */
  setText(text: string | null): void;
  /** Set a rich DOM node shown on hover, or ``null`` to disable the tooltip.
   *  The node is adopted by the bubble; the caller keeps no reference to it. */
  setContent(node: Node | null): void;
  /** Remove listeners and any visible bubble. */
  dispose(): void;
}

export function attachHoverTooltip(target: HTMLElement, options: HoverTooltipOptions = {}): HoverTooltip {
  const className = options.className ?? "dv-tab-hover-tooltip";
  const align = options.align ?? "center";
  // Exactly one of these is set at a time; the other is null.
  let text: string | null = null;
  let content: Node | null = null;
  let bubble: HTMLDivElement | null = null;

  const hasContent = (): boolean => text !== null || content !== null;

  const position = (): void => {
    if (!bubble) {
      return;
    }
    const rect = target.getBoundingClientRect();
    bubble.style.top = `${rect.bottom + 6}px`;
    if (align === "center") {
      // The bubble's own transform pulls it back by half its width (see
      // ``.dv-tab-hover-tooltip``).
      bubble.style.left = `${rect.left + rect.width / 2}px`;
      return;
    }
    // Left-anchored: clamp so a wide card never spills off either viewport edge.
    const width = bubble.offsetWidth;
    const maxLeft = Math.max(8, window.innerWidth - width - 8);
    bubble.style.left = `${Math.min(Math.max(8, rect.left), maxLeft)}px`;
  };

  const fill = (): void => {
    if (!bubble) {
      return;
    }
    if (content !== null) {
      bubble.replaceChildren(content);
    } else {
      bubble.textContent = text;
    }
  };

  const show = (): void => {
    if (!hasContent()) {
      return;
    }
    if (!bubble) {
      bubble = document.createElement("div");
      bubble.className = className;
      document.body.appendChild(bubble);
    }
    fill();
    position();
  };

  const hide = (): void => {
    bubble?.remove();
    bubble = null;
  };

  target.addEventListener("mouseenter", show);
  target.addEventListener("mouseleave", hide);

  const refresh = (): void => {
    if (!hasContent()) {
      hide();
    } else if (bubble) {
      fill();
      position();
    }
  };

  return {
    setText(next: string | null): void {
      text = next;
      content = null;
      refresh();
    },
    setContent(node: Node | null): void {
      content = node;
      text = null;
      refresh();
    },
    dispose(): void {
      target.removeEventListener("mouseenter", show);
      target.removeEventListener("mouseleave", hide);
      hide();
    },
  };
}
