module.exports = {
  data: {
    name: "Split Text",
  },

  category: "Text",
  aliases: ["Cut text", "Trim Text", "Separate text from character thing item text", "Text at position"],

  UI: [
    {
      element: "input",
      name: "Text",
      storeAs: "text",
    },
    "-",
    {
      element: "typedDropdown",
      name: "Split",
      storeAs: "split",
      choices: {
        position: { name: "At Position", field: true },
        text_before: { name: "Before Text", field: true },
        text_after: { name: "After Text", field: true },
      }
    },
    "-",
    {
      element: "store",
      name: "Store Result As",
      storeAs: "store",
    },
  ],
  subtitle: (values, constants) => {
    let split;
    if (values.split.type == 'position') {
      split = `At position ${values.split.value}`
    } else if (values.split.type == 'text_before') {
      split = `Before "${values.split.value}"`
    } else if (values.split.type == 'text_after') {
      split = `After "${values.split.value}"`
    }
    
    return `Split "${values.text}" ${split} - Store As: ${constants.variable(values.store)}`
  },

  async run(values, message, client, bridge) {
    const text = bridge.transf(values.text);
    let result;

    if (values.split.type == 'position') {
      result = text.split('').splice(0, Number(bridge.transf(values.split.value))).join('');
    } else if (values.split.type == 'text_before') {
      result = text.split(bridge.transf(values.split.value))[0];
    } else {
      result = text.split(bridge.transf(values.split.value))[1];
    }

    bridge.store(values.store, result);
  },
};
