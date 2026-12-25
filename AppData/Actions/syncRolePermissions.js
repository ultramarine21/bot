module.exports = {
  data: {
    name: "Sync Role Permissions",
  },
  category: "Roles",
  UI: [
    {
      element: "role",
      name: "Sync Permissions From",
      storeAs: "from"
    },
    "_",
    {
      element: "role",
      name: "Apply Permissions To",
      storeAs: "to"
    }
  ],
  subtitle: (values, constants) => {
    return `From ${constants.role(values.from)} To ${constants.role(values.to)}`
  },
  async run(values, message, client, bridge) {
    let fromRole = await bridge.getRole(values.from);
    let toRole = await bridge.getRole(values.to);

    if (!fromRole || !toRole) return;

    // Copy permissions from source role to target role
    await toRole.edit({
      permissions: fromRole.permissions.allow
    }).catch(() => {});
  },
};