---
name: T470 Directional DDRR Time Pyramid
description: Technical report design for raw electrochemical geometry, directional DDRR flows, ARA Connection coordinates and partial transfer.
colors:
  bg-primary: "bg/primary"
  bg-secondary: "bg/secondary"
  bg-tertiary: "bg/tertiary"
  border-light: "border/light"
  border-default: "border/default"
  text-primary: "text/primary"
  text-secondary: "text/secondary"
  text-tertiary: "text/tertiary"
  icon-accent: "icon/accent"
  chart-blue-500: "blue/500"
  chart-green-700: "green/700"
  chart-purple-500: "purple/500"
typography:
  text-xs-normal: "text/xs/normal - System Sans Variable"
  text-xs-semibold: "text/xs/semibold - System Sans Variable"
  text-sm-normal: "text/sm/normal - System Sans Variable"
  text-sm-medium: "text/sm/medium - System Sans Variable"
  heading-md-medium: "heading/md/medium - System Sans Variable"
  heading-2xl: "heading/2xl - System Sans Variable"
spacing:
  space-12: "24px"
  space-24: "48px"
rounded:
  card: "corner-radius/cr-24"
surfaces:
  report: "1140px shell, 800px reading column, 48px outer gutter"
  dashboard: "1140px shell, 24px outer gutter"
components:
  top-bar: "compact title and source actions"
  metric-card: "one headline metric"
  report-block: "answer-first narrative section"
  chart-block: "neutral chart title plus adjacent interpretation"
  table-list: "auditable exact values"
  popover-menu: "source and detail actions"
implementation:
  app_runtime: "canonical analytics portable report reader"
  artifact: "results/artifact.json"
---

# T470 Directional DDRR Time Pyramid

## Overview

The report is a technical measurement audit. Raw electrochemistry comes first, ARA translations second, controls third and interpretation last. The reader must be able to distinguish observed recovery from an inferred Time-facing complement.

## Colors

Use bg/primary, bg/secondary and bg/tertiary surfaces with border/light and border/default. Use text/primary, text/secondary and text/tertiary. Use icon/accent sparingly. Chart roles use blue/500 for measured Connection, green/700 for inward support and purple/500 for inferred Time; orange/red loss roles remain explicitly labelled so color is never the sole encoding.

## Typography

Use System Sans Variable. Narrative uses text/sm/normal; chart titles use text/sm/medium; metadata uses text/xs/normal and text/xs/semibold; section titles use heading/md/medium and the report title uses heading/2xl.

## Layout

Use a 1140px shell, an 800px narrative column, 48px report gutters and 24px compact gutters. Full-width charts are reserved for multi-series raw curves and trajectory planes. Source limitations sit beside the evidence they qualify.

## Elevation & Depth

Use elevation/01 only for the shell and real overlays. Prefer spacing and borders to decorative depth.

## Shapes

Use corner-radius/cr-24 for report and chart cards. Geometry in the data must not be embellished with decorative circles or cones.

## Components

The top-bar remains compact. Each metric-card has one headline. Each report-block contains one major section. Each chart-block has a neutral title and adjacent interpretation. The table-list exposes exact state, flow and quality values. The popover-menu exposes provenance without interrupting the narrative.

## Do's and Don'ts

Do preserve raw curves, incomplete-channel flags and source-defined intervention labels. Do make the report customizable through manifest titles, section order and compatible chart choices. Don't describe the constructed complement as a directly observed Time wave. Don't pool repeated interventions as independent cells. Don't let a net RRDD balance hide gross inward and outward turnover.

