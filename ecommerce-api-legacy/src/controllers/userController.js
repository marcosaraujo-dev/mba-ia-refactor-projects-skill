const { validateUserId } = require('../utils/validators');
const { MESSAGES } = require('../utils/constants');

function createUserController({ userService }) {
    return {
        async remove(req, res) {
            await userService.deleteUser(validateUserId(req.params.id));
            res.send(MESSAGES.USER_DELETED);
        }
    };
}

module.exports = createUserController;
