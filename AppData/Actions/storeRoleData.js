module.exports = {
  data: { name: "Store Role Data", source: { type: "string", value: "" } },
  category: "Role Data",
  UI: [
    {
      element: "role",
      storeAs: "role",
    },
    "-",
    {
      element: "input",
      storeAs: "dataName",
      name: "Data Name",
      placeholder: "Key",
    },
    "_",
    {
      element: "var",
      storeAs: "source",
      name: "New Value",
      also: {
        string: "Text",
      },
    },
  ],
  compatibility: ["Any"],
  subtitle: (values, constants) => {
    let newValue = values.source;
    if (newValue.type == 'string') {
      newValue = newValue.value;
    } else {
      newValue = constants.variable(newValue);
    }
    return `Role: ${constants.role(values.role)} - Data Name: ${values.dataName} - New Value: ${newValue}`
  },
  async run(values, msg, client, bridge) {
    var storedData = bridge.data.IO.get();

    let role = await bridge.getRole(values.role);

    if (!storedData.roles) {
      storedData.roles = {};
    }

    let dataOverwrite;

    if (!values.source) {
      dataOverwrite = bridge.transf(values.dataValue);
    } else {
      if (values.source.type == "string") {
        dataOverwrite = bridge.transf(values.source.value);
      } else {
        dataOverwrite = bridge.get(values.source);
      }
    }

    if (!storedData.roles[role.id]) {
      storedData.roles[role.id] = {};
    }

    storedData.roles[role.id][bridge.transf(values.dataName)] = dataOverwrite;
    bridge.data.IO.write(storedData);
  },
};
