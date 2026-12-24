// SPDX-License-Identifier: MIT
// Copyright (c) 2026 ProSI Project
pragma solidity 0.8.34;

/// @dev Minimal interface of the fixed PSI asset used by a lock.
interface IPSIAsset {
    function balanceOf(address account) external view returns (uint256);
    function transfer(address recipient, uint256 amount) external returns (bool);
}

/// @title ProSI fixed-beneficiary installment lock
/// @notice Each direct instance holds one scheduled stream. Amounts are PSI base units.
/// @dev The approved asset has eight decimals, exact transfers and truthful balances.
///      Read back the entire constructor schedule and configuration before funding.
contract ProSIVesting {
    struct Checkpoint {
        uint64 timestamp;
        uint192 cumulative;
    }

    error InvalidAsset();
    error InvalidBeneficiary();
    error InvalidStream(uint8 stream);
    error InvalidRowCount();
    error InvalidCheckpoint(uint256 index);
    error IncorrectTerminalCap();
    error Unauthorized();
    error ReentrantClaim();
    error ZeroAmount();
    error ExceedsAvailable(uint256 requested, uint256 available);
    error TransferFailed();
    error InexactTransfer();

    event Released(address indexed beneficiary, uint256 amount, uint256 cumulativeClaimed);

    address public immutable token;
    address public immutable beneficiary;
    uint8 public immutable stream;
    uint256 public immutable cap;

    uint256 public claimed;
    Checkpoint[] private checkpoints;
    // A nonzero initial value avoids paying for zero-to-nonzero storage on ordinary claims.
    uint256 private claimStatus = 1;

    constructor(
        address asset_,
        address beneficiary_,
        uint8 stream_,
        uint64[] memory timestamps,
        uint256[] memory cumulative
    ) {
        if (asset_ == address(0) || asset_.code.length == 0) revert InvalidAsset();
        if (beneficiary_ == address(0) || beneficiary_ == asset_ || beneficiary_ == address(this)) {
            revert InvalidBeneficiary();
        }

        uint256 principal = _principal(stream_);
        uint256 count = stream_ == 3 ? 24 : 84;
        if (timestamps.length != count || cumulative.length != count) revert InvalidRowCount();
        uint64 previousTime;
        uint256 previousAmount;
        for (uint256 i; i < count; ++i) {
            uint64 maturity = timestamps[i];
            uint256 amount = cumulative[i];
            // The maximum allowed principal fits uint192; the cap check precedes the cast.
            if (maturity <= previousTime || amount <= previousAmount || amount > principal) {
                revert InvalidCheckpoint(i);
            }
            checkpoints.push(Checkpoint(maturity, uint192(amount)));
            previousTime = maturity;
            previousAmount = amount;
        }
        if (previousAmount != principal) revert IncorrectTerminalCap();
        token = asset_;
        beneficiary = beneficiary_;
        stream = stream_;
        cap = principal;
    }

    function _principal(uint8 stream_) private pure returns (uint256) {
        if (stream_ == 0) return 760_000_000_000_000;
        if (stream_ == 1) return 210_000_000_000_000;
        if (stream_ == 2) return 105_000_000_000_000;
        if (stream_ == 3) return 420_000_000_000_000;
        revert InvalidStream(stream_);
    }

    function rowCount() external view returns (uint256) {
        return checkpoints.length;
    }

    /// @notice Returns the zero-indexed row. An out-of-range index reverts.
    function row(uint256 index) external view returns (uint64 timestamp, uint256 cumulative) {
        Checkpoint storage point = checkpoints[index];
        return (point.timestamp, point.cumulative);
    }

    /// @notice Cumulative scheduled entitlement, inclusive of a row's exact timestamp.
    function vestedAt(uint256 timestamp) public view returns (uint256) {
        uint256 low;
        uint256 high = checkpoints.length;
        while (low < high) {
            uint256 mid = low + (high - low) / 2;
            if (checkpoints[mid].timestamp <= timestamp) {
                low = mid + 1;
            } else {
                high = mid;
            }
        }
        return low == 0 ? 0 : checkpoints[low - 1].cumulative;
    }

    function unpaidVested() public view returns (uint256) {
        return vestedAt(block.timestamp) - claimed;
    }

    function claimable() external view returns (uint256) {
        return _available(IPSIAsset(token).balanceOf(address(this)));
    }

    function _available(uint256 balance) private view returns (uint256) {
        uint256 unpaid = unpaidVested();
        return unpaid < balance ? unpaid : balance;
    }

    modifier beneficiaryClaim(bool permissionless) {
        if (!permissionless && msg.sender != beneficiary) revert Unauthorized();
        if (claimStatus != 1) revert ReentrantClaim();
        claimStatus = 2;
        _;
        claimStatus = 1;
    }

    function claim(uint256 amount) external beneficiaryClaim(false) {
        if (amount == 0) revert ZeroAmount();
        uint256 balance = IPSIAsset(token).balanceOf(address(this));
        uint256 maximum = _available(balance);
        if (amount > maximum) revert ExceedsAvailable(amount, maximum);
        _release(amount, balance);
    }

    /// @notice Any caller may release matured PSI for market only, always to the fixed beneficiary.
    function claimAll() external beneficiaryClaim(stream == 0) {
        uint256 balance = IPSIAsset(token).balanceOf(address(this));
        uint256 amount = _available(balance);
        if (amount == 0) revert ZeroAmount();
        _release(amount, balance);
    }

    /// @dev Any failure also rolls back claimed, guard state and changes inside the asset.
    function _release(uint256 amount, uint256 lockBalanceBefore) private {
        IPSIAsset asset = IPSIAsset(token);
        uint256 recipientBefore = asset.balanceOf(beneficiary);
        claimed += amount;
        if (!asset.transfer(beneficiary, amount)) revert TransferFailed();

        uint256 recipientAfter = asset.balanceOf(beneficiary);
        if (asset.balanceOf(address(this)) != lockBalanceBefore - amount ||
            recipientAfter < recipientBefore || recipientAfter - recipientBefore != amount) {
            revert InexactTransfer();
        }
        emit Released(beneficiary, amount, claimed);
    }
}
