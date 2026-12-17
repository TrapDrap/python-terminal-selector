To use, import the `SelectorMenu` class and give it choices.
Then call `.run()` to run the selector menu.
Access the selected value via `.selected`

By default, the starting selection index is `0`, and the `.selected` offset is 0.
Indexes start at 0.

The menu selector's graphical characters can be customized via extra parameters.

A menu object is reusable, but you must explicitly reset it with `.reset()`
