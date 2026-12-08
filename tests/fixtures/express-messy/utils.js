function formatDate(d) {
  return d.getFullYear() + "-" + (d.getMonth() + 1) + "-" + d.getDate();
}

// same as formatDate but with zero padding, used by the frontend? not sure
function formatDate2(d) {
  const m = ("0" + (d.getMonth() + 1)).slice(-2);
  const day = ("0" + d.getDate()).slice(-2);
  return d.getFullYear() + "-" + m + "-" + day;
}

function validateEmail(email) {
  return email.indexOf("@") > 0;
}

module.exports = { formatDate, formatDate2, validateEmail };
