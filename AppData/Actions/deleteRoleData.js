module.exports = {
  data: { name: "Delete Role Data", source: { type: "string", value: "" } },
  category: "Role Data",
  UI: [
    {
      element: "role",
      storeAs: "role",
    },
    "-",
    {
      element: "dropdown",
      storeAs: "deleteType",
      extraField: "delete",
      name: "Delete Type",
      choices: [
        { name: "All Data" },
        { name: "Specific Data", placeholder: "Data Name", field: true },
      ]
    },
  ],
  compatibility: ["Any"],
  subtitle: (values, constants) => {
    return `Role: ${constants.role(values.role)} - ${values.deleteType}`
  },
  async run(values, msg, client, bridge) {
    var storedData = bridge.data.IO.get();
    if (!storedData.roles) {
      storedData.roles = {};
    }

    let role = await bridge.getRole(values.role);

    if (values.deleteType == 'All Data') {
      delete storedData.roles[role.id];
    } else {
      delete storedData.roles[role.id][bridge.transf(values.delete)];
    }

    bridge.data.IO.write(storedData);
  },
};