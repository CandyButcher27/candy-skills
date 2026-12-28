# Product UI: dashboards, tools, forms, tables

People use these every day. Speed of reading beats surprise. The signature is often how well the main object is shown.

1. **One question for each screen.** Write it down: "which run failed, and why?" The answer is visible without a click or a scroll. Order the rest by how often it is needed.
2. **Density fits the work.** Rows of 32 to 40 pixels for experts, more for occasional use. Lines and space group things. Use a card only for something that moves or opens on its own.
3. **Numbers:** right-aligned, tabular figures, the same precision in a column, the unit once in the header. Give each number something to compare it with: last week, the limit, the other group.
4. **Charts:** length and position before area and angle. Label lines directly instead of using a legend. The title says the finding. Colour only where it carries meaning, and never colour alone.
5. **Every state exists:** empty (what will be here and how to fill it), loading (keeps the layout), partial, error (what happened and what to do), too much (long names, 10,000 rows), no permission. Try the longest real value.
6. **Forms:** a label above each field; the error beside its field with the fix; keep what was typed; the button says what happens ("Save invoice"). Enter submits. Ask for nothing you do not use.
7. **Actions:** one main action for each view. A dangerous one is named and can be undone, or asks once. Everything works with the keyboard.
8. **State lives in the URL** when someone may want to share or reload it: tab, filter, sort, page.
9. **Take hard parts from a library:** menus, dialogs, comboboxes, date pickers, long tables. Use the project's own; otherwise headless ones such as Radix or Base UI.

An artifact follows the same rules, in one file, with its data inside it, and both themes.
