"""Apply the saved Nature Plot Studio style while building and exporting figures."""

from contextlib import contextmanager
import warnings

from project_style import resolve_style, update_project


@contextmanager
def project_theme(project_root, update=None):
    """Initialize the registry and yield its state inside a scoped Matplotlib theme."""
    import matplotlib as mpl

    result = update_project(project_root, update)
    for message in result["warnings"]:
        warnings.warn(message, stacklevel=2)
    state = result["state"]
    with mpl.rc_context(rc_params(state["style"])):
        yield state


def rc_params(style):
    """Pass the result to matplotlib.rc_context around the figure's own code."""
    style = resolve_style(style)
    fonts = list(dict.fromkeys([style["font_family"], *style["font_fallback"], "DejaVu Sans"]))
    tick_size = style.get("tick_pt", style["body_pt"])
    legend_size = style.get("legend_pt", style["body_pt"])
    return {
        "font.family": "sans-serif",
        "font.sans-serif": fonts,
        "font.size": style["body_pt"],
        "text.color": "black",
        "figure.titlesize": style["title_pt"],
        "figure.titleweight": "bold",
        "axes.titlesize": style["title_pt"],
        "axes.titleweight": "bold",
        "axes.titlecolor": "black",
        "axes.titlelocation": "center",
        "axes.labelsize": style["axis_title_pt"],
        "axes.edgecolor": "black",
        "axes.labelcolor": "black",
        "axes.linewidth": style["spine_pt"],
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": False,
        "axes.labelpad": 2,
        "axes.titlepad": 4,
        "xtick.color": "black",
        "ytick.color": "black",
        "xtick.labelcolor": "black",
        "ytick.labelcolor": "black",
        "xtick.labelsize": tick_size,
        "ytick.labelsize": tick_size,
        "xtick.major.size": style["major_tick_length_pt"],
        "ytick.major.size": style["major_tick_length_pt"],
        "xtick.major.width": style["major_tick_pt"],
        "ytick.major.width": style["major_tick_pt"],
        "xtick.major.pad": style["tick_label_pad_pt"],
        "ytick.major.pad": style["tick_label_pad_pt"],
        "legend.frameon": False,
        "legend.labelcolor": "black",
        "legend.fontsize": legend_size,
        "legend.title_fontsize": style["legend_title_pt"],
        "legend.markerscale": 0.7,
        "legend.handlelength": 0.7,
        "legend.handleheight": 0.7,
        "legend.handletextpad": 0.3,
        "svg.fonttype": "none",
        "pdf.fonttype": 42,
    }


def continuous_scale(spec):
    """Return a Matplotlib (cmap, norm) for a registered continuous scale."""
    import numpy as np
    from matplotlib.colors import ListedColormap, LogNorm, Normalize, to_rgba_array

    stops = spec["stops"]
    values = np.array([stop["value"] for stop in stops], dtype=float)
    if len(values) < 2 or not np.isfinite(values).all() or not np.all(values[1:] > values[:-1]):
        raise ValueError("Continuous scale needs at least two increasing finite stops")
    limits = spec.get("limits", [values[0], values[-1]])
    transform = spec.get("transform", "linear")
    if transform not in ("linear", "log10"):
        raise ValueError("Continuous scale transform must be linear or log10")
    if list(limits) != [values[0], values[-1]]:
        raise ValueError("Continuous scale needs a stop at each limit")
    if transform == "log10" and values[0] <= 0:
        raise ValueError("Log10 continuous scale limits must be positive")
    base_norm = LogNorm if transform == "log10" else Normalize

    class FiniteNorm(base_norm):
        def __call__(self, value, clip=None):
            is_scalar = np.ndim(value) == 0
            value = np.ma.masked_invalid(np.atleast_1d(value))
            if transform == "log10":
                value = np.ma.masked_less_equal(value, 0)
            normalized = super().__call__(value, clip=clip)
            return normalized[0] if is_scalar else normalized

    norm = FiniteNorm(vmin=limits[0], vmax=limits[1], clip=True)
    positions = norm(values).data
    channels = to_rgba_array([stop["color"] for stop in stops]).T

    def interpolate(x):
        return np.stack([np.interp(x, positions, channel) for channel in channels], axis=-1)

    class RGBPalette(ListedColormap):
        def __call__(self, X, alpha=None, bytes=False):
            if np.asarray(X).dtype.kind in "bui":
                return super().__call__(X, alpha=alpha, bytes=bytes)
            values = np.ma.masked_invalid(np.atleast_1d(X))
            rgba = interpolate(values.data)
            if alpha is not None:
                rgba[..., -1] = np.clip(alpha, 0, 1)
            rgba[values.data < 0] = self.get_under()
            rgba[values.data > 1] = self.get_over()
            rgba[np.ma.getmaskarray(values)] = self.get_bad()
            if bytes:
                rgba = np.rint(rgba * 255).astype(np.uint8)
            return tuple(rgba[0]) if np.ndim(X) == 0 else rgba

    cmap = RGBPalette(interpolate(np.linspace(0, 1, 256)), name="cnsplot")
    cmap.set_bad(spec.get("na_color", "#E6E6E6"))
    return cmap, norm
