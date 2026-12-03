# Pass state$style from the initialized .plotskill/style.json.
cnsplot_font <- function(style) {
  candidates <- unique(c(style$font_family, unlist(style$font_fallback)))
  if (requireNamespace("systemfonts", quietly = TRUE)) {
    families <- systemfonts::system_fonts()$family
    found <- match(tolower(candidates), tolower(families), nomatch = 0L)
    if (any(found > 0L)) return(families[found[found > 0L][1L]])
  }
  "sans"
}

theme_cnsplot <- function(style, family = cnsplot_font(style)) {
  # grid uses nominal widths of 1/96 inch on the PDF device.
  pt_to_linewidth <- (96 / 72) / ggplot2::.pt
  tick_pt <- if (is.null(style$tick_pt)) style$body_pt else style$tick_pt
  legend_pt <- if (is.null(style$legend_pt)) style$body_pt else style$legend_pt
  legend_title_pt <- if (is.null(style$legend_title_pt)) style$title_pt else style$legend_title_pt
  tick_padding <- ggplot2::margin(t = style$tick_label_pad_pt, unit = "pt")
  left_tick_padding <- ggplot2::margin(r = style$tick_label_pad_pt, unit = "pt")

  ggplot2::theme_classic(base_size = style$body_pt, base_family = family) +
    ggplot2::theme(
      text = ggplot2::element_text(colour = "black"),
      plot.title.position = "plot",
      plot.title = ggplot2::element_text(
        size = style$title_pt, face = "bold", colour = "black", hjust = 0.5,
        margin = ggplot2::margin(b = 4, unit = "pt")
      ),
      plot.subtitle = ggplot2::element_blank(),
      plot.caption = ggplot2::element_blank(),
      plot.tag = ggplot2::element_blank(),
      axis.title = ggplot2::element_text(size = style$axis_title_pt, colour = "black"),
      axis.title.x.bottom = ggplot2::element_text(margin = ggplot2::margin(t = 2, unit = "pt")),
      axis.title.y.left = ggplot2::element_text(margin = ggplot2::margin(r = 2, unit = "pt")),
      axis.text = ggplot2::element_text(size = tick_pt, colour = "black"),
      axis.text.x.bottom = ggplot2::element_text(margin = tick_padding),
      axis.text.y.left = ggplot2::element_text(margin = left_tick_padding),
      axis.line = ggplot2::element_line(linewidth = style$spine_pt * pt_to_linewidth, colour = "black"),
      axis.ticks = ggplot2::element_line(linewidth = style$major_tick_pt * pt_to_linewidth, colour = "black"),
      axis.ticks.length = grid::unit(style$major_tick_length_pt, "pt"),
      legend.title = ggplot2::element_text(size = legend_title_pt, colour = "black"),
      legend.text = ggplot2::element_text(size = legend_pt, colour = "black"),
      strip.text = ggplot2::element_text(colour = "black"),
      legend.key.size = grid::unit(0.7 * legend_pt, "pt"),
      legend.background = ggplot2::element_blank(),
      legend.key = ggplot2::element_blank()
    )
}

# Evaluate plot construction and export under the project theme.
with_cnsplot_theme <- function(style, code, family = cnsplot_font(style)) {
  previous <- ggplot2::theme_set(theme_cnsplot(style, family))
  on.exit(ggplot2::theme_set(previous), add = TRUE)
  force(code)
}

# Draw each PDF once and inspect the batch in one process before publication.
ggsave_checked_pdf <- function(filename, plot, inspector, ..., python = "python", allow_colored_title = FALSE) {
  if (!length(filename) || any(tolower(tools::file_ext(filename)) != "pdf")) {
    stop("Expected PDF filenames.", call. = FALSE)
  }
  plots <- if (length(filename) == 1L) list(plot) else plot
  if (length(plots) != length(filename) || anyDuplicated(filename)) {
    stop("Supply one plot per distinct PDF filename.", call. = FALSE)
  }
  candidates <- vapply(dirname(filename), function(folder) {
    dir.create(folder, recursive = TRUE, showWarnings = FALSE)
    tempfile(pattern = ".plot-", tmpdir = folder, fileext = ".pdf")
  }, character(1))
  on.exit(unlink(candidates), add = TRUE)
  for (i in seq_along(filename)) ggplot2::ggsave(candidates[i], plot = plots[[i]], ...)
  titles <- vapply(plots, function(p) {
    title <- p$labels$title
    if (!is.character(title) || length(title) != 1L || is.na(title) || grepl("\n", title, fixed = TRUE)) return("")
    # Pass ASCII arguments on Windows even for titles in another script.
    paste(sprintf("%02x", as.integer(charToRaw(enc2utf8(title)))), collapse = "")
  }, character(1))
  options <- c("--check-overlap", paste0("--page-title-utf8=", titles))
  if (allow_colored_title) options <- c(options, "--allow-colored-title")
  report <- suppressWarnings(system2(
    python, c("-B", "-X", "utf8", shQuote(inspector), shQuote(candidates), options),
    stdout = TRUE, stderr = TRUE
  ))
  if (!is.null(attr(report, "status"))) {
    for (i in seq_along(filename)) report <- sub(basename(candidates[i]), basename(filename[i]), report, fixed = TRUE)
    stop(paste(c("Could not verify the PDF text layout.", report), collapse = "\n"), call. = FALSE)
  }
  published <- file.rename(candidates, filename)
  if (!all(published)) stop("Could not publish: ", paste(filename[!published], collapse = ", "), call. = FALSE)
  invisible(filename)
}

# Pass a registered state$continuous entry from jsonlite::read_json().
scale_cnsplot_continuous <- function(spec, aesthetic = "fill") {
  values <- vapply(spec$stops, function(stop) stop$value, numeric(1))
  limits <- if (is.null(spec$limits)) range(values) else unlist(spec$limits)
  transform <- if (is.null(spec$transform)) "linear" else spec$transform
  if (!transform %in% c("linear", "log10")) stop("Continuous scale transform must be linear or log10")
  if (length(values) < 2L || any(!is.finite(values)) || any(diff(values) <= 0) ||
      length(limits) != 2L || !all(limits == range(values))) {
    stop("Continuous scale needs increasing stops at and between its limits")
  }
  if (transform == "log10" && values[1] <= 0) stop("Log10 continuous scale limits must be positive")

  trans <- if (transform == "log10") scales::log10_trans() else scales::identity_trans()
  base_transform <- trans$transform
  trans$transform <- function(x) {
    valid <- is.finite(x)
    if (transform == "log10") valid <- valid & x > 0
    result <- rep(NA_real_, length(x))
    result[valid] <- base_transform(x[valid])
    result
  }
  positions <- scales::rescale(trans$transform(values))
  channels <- grDevices::col2rgb(vapply(spec$stops, function(stop) stop$color, character(1)), alpha = TRUE)
  palette <- function(x) {
    valid <- is.finite(x)
    colors <- rep(NA_character_, length(x))
    if (any(valid)) {
      rgba <- lapply(seq_len(4L), function(i) {
        round(stats::approx(positions, channels[i, ], xout = x[valid], rule = 2)$y)
      })
      colors[valid] <- do.call(grDevices::rgb, c(rgba, list(maxColorValue = 255)))
    }
    colors
  }

  args <- list(
    aesthetics = aesthetic, palette = palette, limits = limits, oob = scales::oob_squish,
    guide = "colourbar",
    breaks = if (is.null(spec$breaks)) ggplot2::waiver() else unlist(spec$breaks),
    na.value = if (is.null(spec$na_color)) "#E6E6E6" else spec$na_color,
    name = if (is.null(spec$label)) ggplot2::waiver() else spec$label
  )
  if ("transform" %in% names(formals(ggplot2::continuous_scale))) {
    args$transform <- trans
  } else {
    args$scale_name <- "cnsplot"
    args$trans <- trans
  }
  do.call(ggplot2::continuous_scale, args)
}
