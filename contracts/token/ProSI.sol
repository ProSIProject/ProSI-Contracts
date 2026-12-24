
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import {ERC20} from "@openzeppelin/contracts@5.0.2/token/ERC20/ERC20.sol";

contract ProSI is ERC20 {

    constructor() ERC20("ProSI", "PSI") {
        _mint(msg.sender, 21_000_000 * 10**8);
    }

    function decimals() public pure override returns (uint8) {
        return 8;
    }
}
