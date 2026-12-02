const { MESSAGES } = require('../config/constants');

function createUserController({ userService }) {
    return {
        async remove(req, res) {
            await userService.remove(req.params.id);
            res.send(MESSAGES.USER_DELETED);
        },
    };
}

module.exports = { createUserController };
