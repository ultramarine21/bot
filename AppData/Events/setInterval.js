module.exports = {
  name: "Set Interval",
  category: "Default",
  nameSchemes: ["Call Every ? Seconds"],
  preventStorage: ["Call Every ? Seconds"],
  initialize(client, data, run) {
    setInterval(() => {
      run([], {})
    }, parseFloat(data[0]) * 1000);
  }
};