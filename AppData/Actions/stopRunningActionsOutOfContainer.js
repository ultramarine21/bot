module.exports = {
  category: "Actions",
  data: {
    name: "Stop Actions Out Of Container",
  },
  UI: [
    {
      element: "typedDropdown",
      name: "Depth",
      storeAs: "depth",
      choices: {
        default: { name: "Default" },
        custom: { name: "Custom", field: true },
      }
    },
    "-",
    {
      element: "toggle",
      storeAs: "recursive",
      name: "Recursive",
      help: {
        title: "Recursive",
        UI: [
          {
            element: "text",
            text: "Recursive",
            header: true,
          },
          {
            element: "text",
            text: `
            When toggled on, actions that lead to your specified container will be stopped.<br>
            For example, if you set the depth to "Custom > 5", the actions at depth 4, 3, 2 and 1 will also be stopped. <br>
            If you're setting recursive on and your depth is set to default, the actions after this action will also be stopped.
            `
          }
        ]
      }
    }
  ],
  subtitle: "Stops Actions Outside the Specified Container",
  compatibility: ["Any"],
  async run(values, message, client, bridge) {
    if (!values.depth || values.depth.type == "default") {
      if (values.recursive) {
        bridge.stopActionRun = true;
      }
      bridge.data.invoker.bridge.stopActionRun = true;
      return
    } else {
      let depth = Number(values.depth.value);
      let currentBridge = bridge.data.invoker.bridge;
      for (let i = 0; i < depth; i++) {
        if (values.recursive) {
          currentBridge.stopActionRun = true;
        }
        currentBridge = currentBridge.data.invoker.bridge;
      }
      currentBridge.data.invoker.bridge.stopActionRun = true;
    }
  },
};
